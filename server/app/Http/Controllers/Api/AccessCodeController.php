<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\AccessCode;
use App\Models\User;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class AccessCodeController extends Controller
{
    /**
     * Generate today's access code for a team member.
     * Only an admin or manager may do this.
     */
    public function generate(Request $request): JsonResponse
    {
        $actor = $request->user();

        // Only admins and managers can issue codes. Members cannot.
        if (! in_array($actor->role, ['admin', 'manager'])) {
            return response()->json([
                'message' => 'Only an admin or manager can issue access codes.',
            ], 403);
        }

        // Which team member is this code for?
        $data = $request->validate([
            'user_id' => ['required', 'integer', 'exists:users,id'],
        ]);

        $target = User::findOrFail($data['user_id']);

        // Make a random 6-digit code, e.g. "048392".
        $code = str_pad((string) random_int(0, 999999), 6, '0', STR_PAD_LEFT);

        // It works until tonight (the nightly cut-off).
        $expiresAt = now()->endOfDay();

        // One active code per person: clear any earlier un-expired codes first,
        // so an old code can't keep working alongside the new one.
        AccessCode::where('user_id', $target->id)
            ->where('expires_at', '>', now())
            ->delete();

        $accessCode = AccessCode::create([
            'user_id' => $target->id,
            'code' => $code,
            'issued_by' => $actor->id,
            'expires_at' => $expiresAt,
        ]);

        return response()->json([
            'message' => 'Access code generated.',
            'code' => $code,
            'for_user' => [
                'id' => $target->id,
                'name' => $target->name,
                'email' => $target->email,
            ],
            'expires_at' => $accessCode->expires_at->toDateTimeString(),
        ], 201);
    }
}
