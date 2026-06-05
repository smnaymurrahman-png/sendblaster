<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Str;

class UserController extends Controller
{
    /**
     * List everyone in the system (the team roster).
     * Only an admin may view this.
     */
    public function index(Request $request): JsonResponse
    {
        if ($request->user()->role !== 'admin') {
            return response()->json([
                'message' => 'Only an admin can view the team list.',
            ], 403);
        }

        $users = User::orderBy('id')->get()->map(fn (User $user) => [
            'id' => $user->id,
            'name' => $user->name,
            'email' => $user->email,
            'role' => $user->role,
            'created_at' => $user->created_at->toDateTimeString(),
        ]);

        return response()->json([
            'count' => $users->count(),
            'users' => $users,
        ]);
    }

    /**
     * Create a new team member (manager or member).
     * Only an admin may do this.
     */
    public function store(Request $request): JsonResponse
    {
        $actor = $request->user();

        // Only admins can create team members.
        if ($actor->role !== 'admin') {
            return response()->json([
                'message' => 'Only an admin can create team members.',
            ], 403);
        }

        // Check the details. Email must be new; role can only be manager/member
        // (an admin cannot be created here, on purpose).
        $data = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'email' => ['required', 'email', 'max:255', 'unique:users,email'],
            'role' => ['required', 'in:manager,member'],
        ]);

        // Make a strong one-time password to hand to the new person.
        $password = Str::password(14);

        $user = User::create([
            'name' => $data['name'],
            'email' => $data['email'],
            'role' => $data['role'],
            'password' => $password, // auto-hashed by the model's 'hashed' cast
        ]);

        return response()->json([
            'message' => 'Team member created. Share the password with them; it is shown only once.',
            'temporary_password' => $password,
            'user' => [
                'id' => $user->id,
                'name' => $user->name,
                'email' => $user->email,
                'role' => $user->role,
            ],
        ], 201);
    }
}
