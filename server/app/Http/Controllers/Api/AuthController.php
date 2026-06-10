<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\AccessCode;
use App\Models\User;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;
use Illuminate\Validation\ValidationException;

class AuthController extends Controller
{
    /**
     * Full SendBlaster login: email + password + today's access code.
     * All three must be correct, or the login is refused.
     */
    public function login(Request $request): JsonResponse
    {
        // Make sure the app sent an email, a password, AND an access code.
        $credentials = $request->validate([
            'email' => ['required', 'email'],
            'password' => ['required', 'string'],
            'code' => ['required', 'string'],
        ]);

        // Look up the user by email.
        $user = User::where('email', $credentials['email'])->first();

        // Reject if no such user, or the password does not match the stored
        // bcrypt hash. We give the SAME message for both so an attacker can't
        // tell whether an email exists.
        if (! $user || ! Hash::check($credentials['password'], $user->password)) {
            throw ValidationException::withMessages([
                'email' => ['These login details are incorrect.'],
            ]);
        }

        // Account must not be blocked by an admin. We check this AFTER the
        // password so we never reveal account status to a wrong guesser.
        if (! $user->is_active) {
            throw ValidationException::withMessages([
                'email' => ['This account has been disabled. Contact your admin.'],
            ]);
        }

        // Password is correct. Now require a valid access code for THIS user:
        // it must match, and not be past its nightly cut-off.
        $accessCode = AccessCode::where('user_id', $user->id)
            ->where('code', $credentials['code'])
            ->where('expires_at', '>', now())
            ->first();

        if (! $accessCode) {
            throw ValidationException::withMessages([
                'code' => ['Your access code is missing, incorrect, or has expired. Ask your admin for today\'s code.'],
            ]);
        }

        // Record when the code was used (for your audit log).
        $accessCode->update(['used_at' => now()]);

        // All three checks passed: hand the app a login "pass" (Sanctum token).
        $token = $user->createToken('sendblaster-app')->plainTextToken;

        return response()->json([
            'message' => 'Login successful.',
            'token' => $token,
            'user' => [
                'id' => $user->id,
                'name' => $user->name,
                'email' => $user->email,
                'role' => $user->role,
            ],
        ]);
    }
}
