<?php

use App\Http\Controllers\Api\AccessCodeController;
use App\Http\Controllers\Api\AuthController;
use App\Http\Controllers\Api\CampaignController;
use App\Http\Controllers\Api\DashboardController;
use App\Http\Controllers\Api\EmailBodyController;
use App\Http\Controllers\Api\LeadController;
use App\Http\Controllers\Api\SmtpAccountController;
use App\Http\Controllers\Api\UserController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

// Step 1 login: email + password. Open (no token needed) so users can sign in.
Route::post('/login', [AuthController::class, 'login']);

// Routes below require a valid login "pass" (Sanctum token).
Route::middleware('auth:sanctum')->group(function () {
    Route::get('/user', function (Request $request) {
        return $request->user();
    });

    // Admin/manager generates today's access code for a team member.
    Route::post('/access-codes', [AccessCodeController::class, 'generate']);

    // Profile settings.
    Route::get('/profile', [\App\Http\Controllers\Api\ProfileController::class, 'show']);
    Route::put('/profile', [\App\Http\Controllers\Api\ProfileController::class, 'update']);
    Route::put('/profile/password', [\App\Http\Controllers\Api\ProfileController::class, 'password']);

    // The home dashboard snapshot.
    Route::get('/dashboard', [DashboardController::class, 'index']);

    // Permanent campaign history.
    Route::get('/history', [\App\Http\Controllers\Api\HistoryController::class, 'index']);

    // Admin views the team roster / creates a new team member.
    Route::get('/users', [UserController::class, 'index']);
    Route::post('/users', [UserController::class, 'store']);

    // Admin blocks/unblocks a team member (the kill switch).
    Route::patch('/users/{id}/status', [UserController::class, 'setStatus']);

    // Sender (SMTP) accounts (max 10): list, upload a file, add one by hand,
    // remove one, or clear all.
    Route::get('/smtp', [SmtpAccountController::class, 'index']);
    Route::post('/smtp', [SmtpAccountController::class, 'store']);
    Route::post('/smtp/add', [SmtpAccountController::class, 'add']);
    Route::get('/smtp/{id}/credentials', [SmtpAccountController::class, 'credentials']);
    Route::delete('/smtp/{id}', [SmtpAccountController::class, 'destroy']);
    Route::delete('/smtp', [SmtpAccountController::class, 'clear']);

    // Email list (recipients): list today's, or upload a fresh set.
    Route::get('/leads', [LeadController::class, 'index']);
    Route::post('/leads', [LeadController::class, 'store']);

    // Saved reusable email templates.
    Route::get('/templates', [\App\Http\Controllers\Api\TemplateController::class, 'index']);
    Route::post('/templates', [\App\Http\Controllers\Api\TemplateController::class, 'store']);
    Route::put('/templates/{id}', [\App\Http\Controllers\Api\TemplateController::class, 'update']);
    Route::delete('/templates/{id}', [\App\Http\Controllers\Api\TemplateController::class, 'destroy']);

    // Saved subject lines (with reference codes).
    Route::get('/subjects', [\App\Http\Controllers\Api\SubjectController::class, 'index']);
    Route::post('/subjects', [\App\Http\Controllers\Api\SubjectController::class, 'store']);
    Route::delete('/subjects/{id}', [\App\Http\Controllers\Api\SubjectController::class, 'destroy']);

    // Email body (the composed message draft, with optional PDF attachment).
    Route::get('/email-body', [EmailBodyController::class, 'show']);
    Route::post('/email-body', [EmailBodyController::class, 'store']);
    Route::get('/email-body/pdf', [EmailBodyController::class, 'pdf']);

    // Campaigns: list + setup data, create, edit, delete, record a run.
    Route::get('/campaigns', [CampaignController::class, 'index']);
    Route::post('/campaigns', [CampaignController::class, 'store']);
    Route::put('/campaigns/{id}', [CampaignController::class, 'update']);
    Route::delete('/campaigns/{id}', [CampaignController::class, 'destroy']);
    Route::post('/campaigns/{number}/complete', [CampaignController::class, 'complete']);
});
