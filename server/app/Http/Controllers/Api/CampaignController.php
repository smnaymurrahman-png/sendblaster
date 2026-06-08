<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Campaign;
use App\Models\EmailBody;
use App\Models\Lead;
use App\Models\SmtpAccount;
use App\Models\Subject;
use App\Models\Template;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class CampaignController extends Controller
{
    private const MAX_LIMIT = 350;

    /**
     * List the user's campaigns + everything the setup form needs (senders
     * with locked state, templates, subjects, the auto-suggested next range).
     */
    public function index(Request $request): JsonResponse
    {
        $uid = $request->user()->id;
        $this->clearExpired($uid);

        $totalLeads = Lead::where('user_id', $uid)->where('expires_at', '>', now())->count();
        $senders = SmtpAccount::where('user_id', $uid)->where('expires_at', '>', now())->get(['id', 'email']);
        $campaigns = Campaign::where('user_id', $uid)->where('expires_at', '>', now())
            ->orderBy('number')->get();
        $templates = Template::where('user_id', $uid)->get(['id', 'name', 'format']);
        $subjects = Subject::where('user_id', $uid)->get(['id', 'code', 'name', 'line']);
        $body = EmailBody::where('user_id', $uid)->first();
        $hasBody = $body && trim((string) $body->body) !== '';

        $used = $campaigns->pluck('smtp_account_id')->filter()->all();
        $sendById = $senders->keyBy('id');
        $tplById = $templates->keyBy('id');
        $subjById = $subjects->keyBy('id');

        $rows = $campaigns->map(function (Campaign $c) use ($sendById, $tplById, $subjById) {
            $tids = $c->template_ids ?? [];
            $tnames = collect($tids)
                ->map(fn ($id) => optional($tplById->get($id))->name)
                ->filter()->values();
            return [
                'id' => $c->id,
                'number' => $c->number,
                'email_limit' => $c->email_limit,
                'lead_start' => $c->lead_start,
                'lead_end' => $c->lead_end,
                'recipients' => max(0, $c->lead_end - $c->lead_start + 1),
                'smtp_account_id' => $c->smtp_account_id,
                'sender_email' => optional($sendById->get($c->smtp_account_id))->email,
                'subject_id' => $c->subject_id,
                'subject_code' => optional($subjById->get($c->subject_id))->code,
                'subject_line' => optional($subjById->get($c->subject_id))->line,
                'template_ids' => $tids,
                'template_names' => $tnames,
                'status' => $c->status,
                'scheduled_at' => optional($c->scheduled_at)->toDateTimeString(),
                'sent_count' => $c->sent_count,
                'failed_count' => $c->failed_count,
                'ready' => $c->smtp_account_id !== null,
            ];
        });

        $maxEnd = (int) $campaigns->max('lead_end');
        $maxNum = (int) $campaigns->max('number');

        return response()->json([
            'total_leads' => $totalLeads,
            'has_body' => $hasBody,
            'max_limit' => self::MAX_LIMIT,
            'next_start' => min($maxEnd + 1, max(1, $totalLeads)),
            'next_number' => $maxNum + 1,
            'campaigns' => $rows,
            'senders' => $senders->map(fn ($s) => [
                'id' => $s->id, 'email' => $s->email, 'locked' => in_array($s->id, $used, true),
            ]),
            'templates' => $templates,
            'subjects' => $subjects,
        ]);
    }

    /** Create a campaign. Account must be free (not used by another campaign). */
    public function store(Request $request): JsonResponse
    {
        $uid = $request->user()->id;
        $this->clearExpired($uid);
        $data = $this->validateCampaign($request);

        if ($this->accountTaken($uid, $data['smtp_account_id'])) {
            return response()->json(['message' => 'That sender is already used by another campaign.'], 422);
        }

        $totalLeads = Lead::where('user_id', $uid)->where('expires_at', '>', now())->count();
        $start = $data['lead_start'];
        $end = min($start + $data['email_limit'] - 1, max($start, $totalLeads));
        $number = (int) Campaign::where('user_id', $uid)->where('expires_at', '>', now())->max('number') + 1;

        Campaign::create([
            'user_id' => $uid,
            'number' => $number,
            'email_limit' => $data['email_limit'],
            'smtp_account_id' => $data['smtp_account_id'],
            'subject_id' => $data['subject_id'] ?? null,
            'template_ids' => $data['template_ids'] ?? [],
            'lead_start' => $start,
            'lead_end' => $end,
            'status' => ! empty($data['scheduled_at']) ? 'scheduled' : 'draft',
            'scheduled_at' => $data['scheduled_at'] ?? null,
            'expires_at' => now()->endOfDay(),
        ]);

        return response()->json(['message' => "Campaign {$number} created."], 201);
    }

    /** Edit a campaign. */
    public function update(Request $request, int $id): JsonResponse
    {
        $uid = $request->user()->id;
        $campaign = Campaign::where('id', $id)->where('user_id', $uid)
            ->where('expires_at', '>', now())->first();
        if (! $campaign) {
            return response()->json(['message' => 'Campaign not found.'], 404);
        }
        $data = $this->validateCampaign($request);
        if ($this->accountTaken($uid, $data['smtp_account_id'], $campaign->id)) {
            return response()->json(['message' => 'That sender is already used by another campaign.'], 422);
        }

        $totalLeads = Lead::where('user_id', $uid)->where('expires_at', '>', now())->count();
        $start = $data['lead_start'];
        $end = min($start + $data['email_limit'] - 1, max($start, $totalLeads));

        $campaign->update([
            'email_limit' => $data['email_limit'],
            'smtp_account_id' => $data['smtp_account_id'],
            'subject_id' => $data['subject_id'] ?? null,
            'template_ids' => $data['template_ids'] ?? [],
            'lead_start' => $start,
            'lead_end' => $end,
            'status' => ! empty($data['scheduled_at']) ? 'scheduled' : 'draft',
            'scheduled_at' => $data['scheduled_at'] ?? null,
        ]);

        return response()->json(['message' => "Campaign {$campaign->number} updated."]);
    }

    public function destroy(Request $request, int $id): JsonResponse
    {
        $campaign = Campaign::where('id', $id)->where('user_id', $request->user()->id)->first();
        if (! $campaign) {
            return response()->json(['message' => 'Campaign not found.'], 404);
        }
        $campaign->delete();

        return response()->json(['message' => 'Campaign deleted.']);
    }

    /** Record the outcome of a campaign run (test or live), by campaign number. */
    public function complete(Request $request, int $number): JsonResponse
    {
        $uid = $request->user()->id;
        $data = $request->validate([
            'sent_count' => ['required', 'integer', 'min:0'],
            'failed_count' => ['required', 'integer', 'min:0'],
            'test' => ['required', 'boolean'],
        ]);
        $campaign = Campaign::where('user_id', $uid)->where('number', $number)
            ->where('expires_at', '>', now())->first();
        if (! $campaign) {
            return response()->json(['message' => 'That campaign does not exist.'], 404);
        }
        $campaign->sent_count = $data['sent_count'];
        $campaign->failed_count = $data['failed_count'];
        $campaign->status = $data['test'] ? 'tested' : 'sent';
        $campaign->save();

        if (! $data['test']) {
            if ($campaign->smtp_account_id && $data['sent_count'] > 0) {
                SmtpAccount::where('id', $campaign->smtp_account_id)
                    ->increment('sent_today', $data['sent_count']);
            }
            // Permanent history record for the History page.
            \App\Models\CampaignRun::create([
                'user_id' => $uid,
                'lead_start' => $campaign->lead_start,
                'lead_end' => $campaign->lead_end,
                'account_email' => optional(SmtpAccount::find($campaign->smtp_account_id))->email,
                'sent_count' => $data['sent_count'],
                'failed_count' => $data['failed_count'],
            ]);
        }

        return response()->json(['message' => 'Campaign run recorded.']);
    }

    // ── helpers ─────────────────────────────────────────────────────────
    private function validateCampaign(Request $request): array
    {
        return $request->validate([
            'email_limit' => ['required', 'integer', 'min:1', 'max:' . self::MAX_LIMIT],
            'lead_start' => ['required', 'integer', 'min:1'],
            'smtp_account_id' => ['required', 'integer', 'exists:smtp_accounts,id'],
            'subject_id' => ['nullable', 'integer'],
            'template_ids' => ['nullable', 'array'],
            'template_ids.*' => ['integer'],
            'scheduled_at' => ['nullable', 'date'],
        ]);
    }

    /** Remove yesterday's expired campaigns so number slots free up. */
    private function clearExpired(int $uid): void
    {
        Campaign::where('user_id', $uid)->where('expires_at', '<', now())->delete();
    }

    private function accountTaken(int $uid, int $accountId, ?int $exceptId = null): bool
    {
        return Campaign::where('user_id', $uid)
            ->where('expires_at', '>', now())
            ->where('smtp_account_id', $accountId)
            ->when($exceptId, fn ($q) => $q->where('id', '!=', $exceptId))
            ->exists();
    }
}
