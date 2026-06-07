<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Sender email accounts uploaded by a team member (format email;password).
     * Up to 10 per person. The password is stored ENCRYPTED (never readable).
     * Each set expires at the end of the day, matching the access code, so the
     * previous day's senders fall away automatically.
     */
    public function up(): void
    {
        Schema::create('smtp_accounts', function (Blueprint $table) {
            $table->id();

            // Who uploaded it. Their accounts vanish if the user is deleted.
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();

            // The sender email address (shown back to the user).
            $table->string('email');

            // The sender password — stored encrypted via the model cast.
            // 'text' because encrypted values are much longer than the original.
            $table->text('password');

            // When this account stops being usable (nightly cut-off).
            $table->timestamp('expires_at');

            $table->timestamps();

            $table->index(['user_id', 'expires_at']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('smtp_accounts');
    }
};
