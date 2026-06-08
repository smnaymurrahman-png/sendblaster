<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;

class ProfileController extends Controller
{
    /** Return the logged-in user's details. */
    public function show(Request $request): JsonResponse
    {
        $u = $request->user();

        return response()->json(['name' => $u->name, 'email' => $u->email, 'role' => $u->role]);
    }

    /** Update name + email. */
    public function update(Request $request): JsonResponse
    {
        $u = $request->user();
        $data = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'email' => ['required', 'email', 'max:255', 'unique:users,email,' . $u->id],
        ]);
        $u->update($data);

        return response()->json([
            'message' => 'Profile updated.',
            'user' => ['name' => $u->name, 'email' => $u->email, 'role' => $u->role],
        ]);
    }

    /** Change password (requires the current one). */
    public function password(Request $request): JsonResponse
    {
        $u = $request->user();
        $data = $request->validate([
            'current_password' => ['required', 'string'],
            'new_password' => ['required', 'string', 'min:8', 'confirmed'],
        ]);
        if (! Hash::check($data['current_password'], $u->password)) {
            return response()->json(['message' => 'Your current password is incorrect.'], 422);
        }
        $u->password = $data['new_password']; // hashed by the model cast
        $u->save();

        return response()->json(['message' => 'Password updated.']);
    }
}
