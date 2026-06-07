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

    /** Max emails one sender may send per day (provider-safe default). */
    public const DAILY_LIMIT = 400;

    /**
     * List the current (non-expired) sender accounts for the logged-in user.
     * Passwords are never sent back — only the email addresses.
     */
    public function index(Request $request): JsonResponse
    {
        return $this->listResponse($request->user()->id);
    }

    /**
     * Add a set of sender accounts from an uploaded file (email;password rows
     * already parsed by the app). Adds to the existing list (does not replace),
     * skipping duplicates and stopping at the 10-account limit.
     */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'accounts' => ['required', 'array', 'min:1'],
            'accounts.*.email' => ['required', 'email'],
            'accounts.*.password' => ['required', 'string'],
        ]);

        $user = $request->user();
        $existing = $this->currentEmails($user->id);
        $count = count($existing);
        $expiresAt = now()->endOfDay();

        $added = 0;
        $skipped = 0;
        foreach ($data['accounts'] as $row) {
            $emailKey = strtolower($row['email']);
            if ($count >= self::MAX_ACCOUNTS || in_array($emailKey, $existing, true)) {
                $skipped++;
                continue;
            }
            SmtpAccount::create([
                'user_id' => $user->id,
                'email' => $row['email'],
                'password' => $row['password'], // encrypted by the model cast
                'expires_at' => $expiresAt,
            ]);
            $existing[] = $emailKey;
            $count++;
            $added++;
        }

        $message = "Added {$added} sender(s).";
        if ($skipped > 0) {
            $message .= " Skipped {$skipped} (duplicates or over the {$this->maxText()} limit).";
        }

        return $this->listResponse($user->id, $message, 201);
    }

    /**
     * Add ONE sender account typed in by hand.
     */
    public function add(Request $request): JsonResponse
    {
        $data = $request->validate([
            'email' => ['required', 'email'],
            'password' => ['required', 'string'],
        ]);

        $user = $request->user();
        $existing = $this->currentEmails($user->id);

        if (count($existing) >= self::MAX_ACCOUNTS) {
            return response()->json(
                ['message' => "You already have the maximum of " . self::MAX_ACCOUNTS . " senders."],
                422
            );
        }
        if (in_array(strtolower($data['email']), $existing, true)) {
            return response()->json(['message' => 'That sender is already in your list.'], 422);
        }

        SmtpAccount::create([
            'user_id' => $user->id,
            'email' => $data['email'],
            'password' => $data['password'], // encrypted by the model cast
            'expires_at' => now()->endOfDay(),
        ]);

        return $this->listResponse($user->id, 'Sender added.', 201);
    }

    /**
     * Remove one sender account by id (must belong to the user).
     */
    public function destroy(Request $request, int $id): JsonResponse
    {
        $user = $request->user();

        $account = SmtpAccount::where('id', $id)
            ->where('user_id', $user->id)
            ->first();

        if (! $account) {
            return response()->json(['message' => 'That sender was not found.'], 404);
        }

        $account->delete();

        return $this->listResponse($user->id, 'Sender removed.');
    }

    /**
     * Remove all of the user's sender accounts.
     */
    public function clear(Request $request): JsonResponse
    {
        SmtpAccount::where('user_id', $request->user()->id)->delete();

        return $this->listResponse($request->user()->id, 'All senders cleared.');
    }

    /**
     * Return ONE sender's email + decrypted password, for the owner only.
     * The desktop app needs this to log in to the mail server and send.
     */
    public function credentials(Request $request, int $id): JsonResponse
    {
        $account = SmtpAccount::where('id', $id)
            ->where('user_id', $request->user()->id)
            ->where('expires_at', '>', now())
            ->first();

        if (! $account) {
            return response()->json(['message' => 'That sender was not found.'], 404);
        }

        return response()->json([
            'email' => $account->email,
            'password' => $account->password, // decrypted by the model cast
            'sent_today' => $account->sent_today,
            'daily_limit' => self::DAILY_LIMIT,
            'remaining' => max(0, self::DAILY_LIMIT - $account->sent_today),
        ]);
    }

    // ── Helpers ─────────────────────────────────────────────────────────

    /** Lowercased emails of the user's current (non-expired) senders. */
    private function currentEmails(int $userId): array
    {
        return SmtpAccount::where('user_id', $userId)
            ->where('expires_at', '>', now())
            ->pluck('email')
            ->map(fn ($email) => strtolower($email))
            ->all();
    }

    /** A standard list response, optionally with a message + status. */
    private function listResponse(int $userId, ?string $message = null, int $status = 200): JsonResponse
    {
        // Which campaign (if any) is using each sender — so the UI can show it
        // and lock it from reuse.
        $inUse = \App\Models\Campaign::where('user_id', $userId)
            ->where('expires_at', '>', now())
            ->whereNotNull('smtp_account_id')
            ->pluck('number', 'smtp_account_id'); // [smtp_account_id => campaign number]

        $accounts = SmtpAccount::where('user_id', $userId)
            ->where('expires_at', '>', now())
            ->orderBy('id')
            ->get()
            ->map(fn (SmtpAccount $a) => [
                'id' => $a->id,
                'email' => $a->email,
                'in_use' => $inUse[$a->id] ?? null,
            ]);

        $payload = [
            'count' => $accounts->count(),
            'max' => self::MAX_ACCOUNTS,
            'daily_limit' => self::DAILY_LIMIT,
            'accounts' => $accounts,
        ];
        if ($message !== null) {
            $payload['message'] = $message;
        }

        return response()->json($payload, $status);
    }

    private function maxText(): int
    {
        return self::MAX_ACCOUNTS;
    }
}
