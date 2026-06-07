<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class SmtpAccount extends Model
{
    protected $fillable = [
        'user_id',
        'email',
        'password',
        'sent_today',
        'expires_at',
    ];

    protected function casts(): array
    {
        return [
            // Laravel encrypts on save and decrypts on read automatically.
            'password' => 'encrypted',
            'expires_at' => 'datetime',
        ];
    }

    /**
     * The team member who uploaded this sender account.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
