<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Campaign;
use App\Models\EmailBody;
use App\Models\Lead;
use App\Models\SmtpAccount;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class CampaignController extends Controller
{
    private const LEADS_PER_CAMPAIGN = 100;
    private const MAX_CAMPAIGNS = 10;

    /**
     * Build today's campaign slots from the current list + senders.
     * Each slot covers a 100-person slice of the list. Saved config (chosen
     * sender, status) is kept; on a new day everything resets.
     */
    public function index(Request $request): JsonResponse
    {
        $user = $request->user();

        $totalLeads = Lead::where('user_id', $user->id)
            ->where('expires_at', '>', now())
            ->count();

        $senders = SmtpAccount::where('user_id', $user->id)
            ->where('expires_at', '>', now())
            ->orderBy('id')
            ->get(['id', 'email']);
        $senderIds = $senders->pluck('id')->all();

        $body = EmailBody::where('user_id', $user->id)->first();
        $hasBody = $body && trim((string) $body->body) !== '';

        $needed = min(
            self::MAX_CAMPAIGNS,
            (int) ceil($totalLeads / self::LEADS_PER_CAMPAIGN)
        );

        $campaigns = [];
        for ($n = 1; $n <= $needed; $n++) {
            $start = ($n - 1) * self::LEADS_PER_CAMPAIGN + 1;
            $end = min($n * self::LEADS_PER_CAMPAIGN, $totalLeads);

            $campaign = Campaign::firstOrNew([
                'user_id' => $user->id,
                'number' => $n,
            ]);

            // Fresh slot, or a stale one from a previous day → (re)initialise.
            if (! $campaign->exists || $campaign->expires_at < now()) {
                $campaign->fill([
                    'smtp_account_id' => null,
                    'status' => 'draft',
                    'scheduled_at' => null,
                    'sent_count' => 0,
                    'failed_count' => 0,
                    'expires_at' => now()->endOfDay(),
                ]);
            }

            // Keep the slice in step with the current list size.
            $campaign->lead_start = $start;
            $campaign->lead_end = $end;

            // Drop a sender that no longer exists.
            if ($campaign->smtp_account_id && ! in_array($campaign->smtp_account_id, $senderIds, true)) {
                $campaign->smtp_account_id = null;
            }

            $campaign->save();

            $senderEmail = optional(
                $senders->firstWhere('id', $campaign->smtp_account_id)
            )->email;

            $campaigns[] = [
                'number' => $n,
                'lead_start' => $start,
                'lead_end' => $end,
                'recipients' => $end - $start + 1,
                'smtp_account_id' => $campaign->smtp_account_id,
                'sender_email' => $senderEmail,
                'status' => $campaign->status,
                'scheduled_at' => optional($campaign->scheduled_at)->toDateTimeString(),
                'sent_count' => $campaign->sent_count,
                'failed_count' => $campaign->failed_count,
                'ready' => $campaign->smtp_account_id !== null && $hasBody,
            ];
        }

        return response()->json([
            'total_leads' => $totalLeads,
            'leads_per_campaign' => self::LEADS_PER_CAMPAIGN,
            'max_campaigns' => self::MAX_CAMPAIGNS,
            'has_body' => $hasBody,
            'senders' => $senders,
            'campaigns' => $campaigns,
        ]);
    }

    /**
     * Update one campaign: assign/clear its sender, and/or set/clear a
     * scheduled time. Only the fields actually sent are changed.
     */
    public function update(Request $request, int $number): JsonResponse
    {
        $user = $request->user();

        $data = $request->validate([
            'smtp_account_id' => ['sometimes', 'nullable', 'integer'],
            'scheduled_at' => ['sometimes', 'nullable', 'date'],
        ]);

        $campaign = Campaign::where('user_id', $user->id)
            ->where('number', $number)
            ->where('expires_at', '>', now())
            ->first();

        if (! $campaign) {
            return response()->json(['message' => 'That campaign does not exist.'], 404);
        }

        if ($request->has('smtp_account_id')) {
            // A chosen sender must be one of this user's current senders.
            if (! empty($data['smtp_account_id'])) {
                $owns = SmtpAccount::where('id', $data['smtp_account_id'])
                    ->where('user_id', $user->id)
                    ->where('expires_at', '>', now())
                    ->exists();
                if (! $owns) {
                    return response()->json(['message' => 'That sender is not available.'], 422);
                }
            }
            $campaign->smtp_account_id = $data['smtp_account_id'] ?: null;
        }

        if ($request->has('scheduled_at')) {
            if (! empty($data['scheduled_at'])) {
                $campaign->scheduled_at = $data['scheduled_at'];
                $campaign->status = 'scheduled';
            } else {
                $campaign->scheduled_at = null;
                if ($campaign->status === 'scheduled') {
                    $campaign->status = 'draft';
                }
            }
        }

        $campaign->save();

        return response()->json(['message' => 'Campaign updated.']);
    }

    /**
     * Record the outcome of a campaign run (test or live) reported by the app.
     * Test runs are marked 'tested'; real runs 'sent'.
     */
    public function complete(Request $request, int $number): JsonResponse
    {
        $user = $request->user();

        $data = $request->validate([
            'sent_count' => ['required', 'integer', 'min:0'],
            'failed_count' => ['required', 'integer', 'min:0'],
            'test' => ['required', 'boolean'],
        ]);

        $campaign = Campaign::where('user_id', $user->id)
            ->where('number', $number)
            ->where('expires_at', '>', now())
            ->first();

        if (! $campaign) {
            return response()->json(['message' => 'That campaign does not exist.'], 404);
        }

        $campaign->sent_count = $data['sent_count'];
        $campaign->failed_count = $data['failed_count'];
        $campaign->status = $data['test'] ? 'tested' : 'sent';
        $campaign->save();

        // A real run counts against the sender's daily limit.
        if (! $data['test'] && $campaign->smtp_account_id && $data['sent_count'] > 0) {
            \App\Models\SmtpAccount::where('id', $campaign->smtp_account_id)
                ->increment('sent_today', $data['sent_count']);
        }

        return response()->json(['message' => 'Campaign run recorded.']);
    }
}
