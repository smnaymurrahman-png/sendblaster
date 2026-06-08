<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Subject;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class SubjectController extends Controller
{
    /** List the user's saved subjects (newest first). */
    public function index(Request $request): JsonResponse
    {
        $subjects = Subject::where('user_id', $request->user()->id)
            ->orderByDesc('id')
            ->get(['id', 'code', 'name', 'line']);

        return response()->json(['subjects' => $subjects]);
    }

    /** Create a subject with the next reference code (SUB-001, SUB-002…). */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'line' => ['required', 'string', 'max:500'],
        ]);

        $userId = $request->user()->id;

        // Next number = highest existing SUB-### for this user + 1.
        $max = 0;
        foreach (Subject::where('user_id', $userId)->pluck('code') as $code) {
            if (preg_match('/(\d+)/', $code, $m)) {
                $max = max($max, (int) $m[1]);
            }
        }
        $code = 'SUB-' . str_pad((string) ($max + 1), 3, '0', STR_PAD_LEFT);

        Subject::create([
            'user_id' => $userId,
            'code' => $code,
            'name' => $data['name'],
            'line' => $data['line'],
        ]);

        return response()->json(['message' => "Subject {$code} added.", 'code' => $code], 201);
    }

    /** Delete a subject (owner only). */
    public function destroy(Request $request, int $id): JsonResponse
    {
        $subject = Subject::where('id', $id)
            ->where('user_id', $request->user()->id)->first();
        if (! $subject) {
            return response()->json(['message' => 'Subject not found.'], 404);
        }
        $subject->delete();

        return response()->json(['message' => 'Subject deleted.']);
    }
}
