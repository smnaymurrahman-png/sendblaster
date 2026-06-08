<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\CampaignRun;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class HistoryController extends Controller
{
    /**
     * Totals + the permanent list of completed (live) campaign runs.
     */
    public function index(Request $request): JsonResponse
    {
        $runs = CampaignRun::where('user_id', $request->user()->id)
            ->orderByDesc('id')
            ->get();

        $totalSent = (int) $runs->sum('sent_count');
        $totalFailed = (int) $runs->sum('failed_count');
        $attempted = $totalSent + $totalFailed;
        $avgSuccess = $attempted > 0 ? round($totalSent / $attempted * 100, 1) : 0;

        $rows = $runs->map(function (CampaignRun $r) {
            $att = $r->sent_count + $r->failed_count;
            return [
                'range' => "{$r->lead_start}–{$r->lead_end}",
                'account_email' => $r->account_email,
                'sent_count' => $r->sent_count,
                'failed_count' => $r->failed_count,
                'success' => $att > 0 ? round($r->sent_count / $att * 100) . '%' : '—',
                'date' => $r->created_at->toDateString(),
            ];
        });

        return response()->json([
            'total_sent' => $totalSent,
            'completed' => $runs->count(),
            'avg_success' => $avgSuccess,
            'runs' => $rows,
        ]);
    }
}
