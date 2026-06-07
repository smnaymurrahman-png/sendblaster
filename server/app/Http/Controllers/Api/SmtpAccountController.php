<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\SmtpAccount;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class SmtpAccountController extends Controller
{
    /** A team member may have at most this many sender accounts. */
    private const MAX_ACCOUNTS = 10;

    /**
     * List the current (non-expired) sender accounts for the logged-in user.
     * Passwords are never sent back — only the email addresses.
     */
    public function index(Request $request): JsonResponse
    {
        $accounts = SmtpAccount::where('user_id', $request->user()->id)
            ->where('expires_at', '>', now())
            ->orderBy('id')
            ->get()
            ->map(fn (SmtpAccount $a) => [
                'id' => $a->id,
                'email' => $a->email,
            ]);

        return response()->json([
            'count' => $accounts->count(),
            'max' => self::MAX_ACCOUNTS,
            'accounts' => $accounts,
        ]);
    }

    /**
     * Replace today's sender accounts with an uploaded set (email;password
     * rows already parsed by the app). Up to 10. Passwords are stored encrypted
     * and expire tonight, so yesterday's set never lingers.
     */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'accounts' => ['required', 'array', 'min:1', 'max:' . self::MAX_ACCOUNTS],
            'accounts.*.email' => ['required', 'email'],
            'accounts.*.password' => ['required', 'string'],
        ]);

        $user = $request->user();
        $expiresAt = now()->endOfDay();

        // A fresh upload replaces the whole set for this user.
        SmtpAccount::where('user_id', $user->id)->delete();

        foreach ($data['accounts'] as $row) {
            SmtpAccount::create([
                'user_id' => $user->id,
                'email' => $row['email'],
                'password' => $row['password'], // encrypted by the model cast
                'expires_at' => $expiresAt,
            ]);
        }

        $accounts = SmtpAccount::where('user_id', $user->id)
            ->where('expires_at', '>', now())
            ->orderBy('id')
            ->get()
            ->map(fn (SmtpAccount $a) => ['id' => $a->id, 'email' => $a->email]);

        return response()->json([
            'message' => $accounts->count() . ' sender account(s) saved. They expire tonight.',
            'count' => $accounts->count(),
            'max' => self::MAX_ACCOUNTS,
            'accounts' => $accounts,
        ], 201);
    }
}
