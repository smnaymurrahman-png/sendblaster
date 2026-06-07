<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Lead;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class LeadController extends Controller
{
    /** A list may hold at most this many people (10 campaigns x 100). */
    private const MAX_LEADS = 1000;

    /**
     * List today's recipients for the logged-in user.
     */
    public function index(Request $request): JsonResponse
    {
        $leads = Lead::where('user_id', $request->user()->id)
            ->where('expires_at', '>', now())
            ->orderBy('id')
            ->get()
            ->map(fn (Lead $lead) => [
                'id' => $lead->id,
                'full_name' => $lead->full_name,
                'email' => $lead->email,
                'address' => $lead->address,
                'gender' => $lead->gender,
                'phone' => $lead->phone,
            ]);

        return response()->json([
            'count' => $leads->count(),
            'max' => self::MAX_LEADS,
            'leads' => $leads,
        ]);
    }

    /**
     * Replace today's list with an uploaded set (rows already parsed by the
     * app from the CSV). Required: full_name, email, address, gender.
     * Phone optional. Expires tonight so yesterday's list never lingers.
     */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'leads' => ['required', 'array', 'min:1', 'max:' . self::MAX_LEADS],
            'leads.*.full_name' => ['required', 'string', 'max:255'],
            'leads.*.email' => ['required', 'email', 'max:255'],
            'leads.*.address' => ['required', 'string', 'max:1000'],
            'leads.*.gender' => ['required', 'string', 'max:50'],
            'leads.*.phone' => ['nullable', 'string', 'max:50'],
        ]);

        $user = $request->user();
        $expiresAt = now()->endOfDay();

        // A fresh upload replaces the whole list for this user.
        Lead::where('user_id', $user->id)->delete();

        $rows = array_map(fn ($row) => [
            'user_id' => $user->id,
            'full_name' => $row['full_name'],
            'email' => $row['email'],
            'address' => $row['address'],
            'gender' => $row['gender'],
            'phone' => $row['phone'] ?? null,
            'expires_at' => $expiresAt,
            'created_at' => now(),
            'updated_at' => now(),
        ], $data['leads']);

        // Insert in chunks so a big list stays fast and within limits.
        foreach (array_chunk($rows, 200) as $chunk) {
            Lead::insert($chunk);
        }

        $count = Lead::where('user_id', $user->id)
            ->where('expires_at', '>', now())
            ->count();

        return response()->json([
            'message' => "{$count} recipient(s) saved. The list clears tonight.",
            'count' => $count,
            'max' => self::MAX_LEADS,
        ], 201);
    }
}
