<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Campaign;
use App\Models\EmailBody;
use App\Models\Lead;
use App\Models\SmtpAccount;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class DashboardController extends Controller
{
    /**
     * A plain-language snapshot of today: recipients, senders, campaigns,
     * and how many emails have actually been sent.
     */
    public function index(Request $request): JsonResponse
    {
        $userId = $request->user()->id;

        $recipients = Lead::where('user_id', $userId)
            ->where('expires_at', '>', now())->count();

        $senders = SmtpAccount::where('user_id', $userId)
            ->where('expires_at', '>', now())->count();

        $campaigns = Campaign::where('user_id', $userId)
            ->where('expires_at', '>', now())->get();

        $body = EmailBody::where('user_id', $userId)->first();

        return response()->json([
            'recipients' => $recipients,
            'senders' => $senders,
            'has_body' => $body && trim((string) $body->body) !== '',
            'campaigns_total' => $campaigns->count(),
            'campaigns_sent' => $campaigns->where('status', 'sent')->count(),
            'campaigns_tested' => $campaigns->where('status', 'tested')->count(),
            'campaigns_scheduled' => $campaigns->where('status', 'scheduled')->count(),
            'emails_sent' => (int) $campaigns->sum('sent_count'),
            'emails_failed' => (int) $campaigns->sum('failed_count'),
        ]);
    }
}
