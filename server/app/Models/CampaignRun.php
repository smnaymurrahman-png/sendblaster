<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class CampaignRun extends Model
{
    protected $fillable = [
        'user_id', 'lead_start', 'lead_end', 'account_email', 'sent_count', 'failed_count',
    ];

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
