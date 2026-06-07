<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Campaigns 1–10. Each campaign covers a 100-person slice of the day's
     * list (1–100, 101–200, …) sent from one chosen sender account, using the
     * saved email body. Campaigns belong to the day's data, so like SMTP/lists
     * they expire tonight and rebuild fresh the next day.
     */
    public function up(): void
    {
        Schema::create('campaigns', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')->constrained()->cascadeOnDelete();

            // Which campaign slot (1–10).
            $table->unsignedTinyInteger('number');

            // The chosen sender. Cleared if that sender is removed.
            $table->foreignId('smtp_account_id')->nullable()
                ->constrained('smtp_accounts')->nullOnDelete();

            // The 1-based slice of the list this campaign covers.
            $table->unsignedInteger('lead_start');
            $table->unsignedInteger('lead_end');

            // draft → scheduled → sending → sent (or failed).
            $table->string('status')->default('draft');
            $table->timestamp('scheduled_at')->nullable();

            // Running tallies as the campaign sends.
            $table->unsignedInteger('sent_count')->default(0);
            $table->unsignedInteger('failed_count')->default(0);

            // Nightly cut-off, matching the day's data.
            $table->timestamp('expires_at');

            $table->timestamps();

            $table->unique(['user_id', 'number']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('campaigns');
    }
};
