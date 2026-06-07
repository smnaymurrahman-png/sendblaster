<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class EmailBody extends Model
{
    protected $fillable = [
        'user_id',
        'subject',
        'body',
        'format',
        'include_unsubscribe',
        'pdf_filename',
        'pdf_path',
    ];

    protected function casts(): array
    {
        return [
            'include_unsubscribe' => 'boolean',
        ];
    }

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
