<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Lead extends Model
{
    protected $fillable = [
        'user_id',
        'full_name',
        'email',
        'address',
        'gender',
        'phone',
        'expires_at',
    ];

    protected function casts(): array
    {
        return [
            'expires_at' => 'datetime',
        ];
    }

    /**
     * The team member who uploaded this list.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
