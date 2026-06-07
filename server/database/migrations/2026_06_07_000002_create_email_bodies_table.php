<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * The composed email a team member writes (subject + body + options).
     * One saved draft per user. Unlike SMTP/lists this does NOT expire nightly
     * — the message is the user's work and should survive the daily reset.
     * An optional PDF attachment is stored on disk; we keep its name + path.
     */
    public function up(): void
    {
        Schema::create('email_bodies', function (Blueprint $table) {
            $table->id();

            // One draft per user.
            $table->foreignId('user_id')->unique()->constrained()->cascadeOnDelete();

            $table->string('subject')->nullable();
            $table->longText('body')->nullable();

            // 'html' (rich) or 'text' (plain).
            $table->string('format')->default('html');

            // Unsubscribe line is required in V1, so default it on.
            $table->boolean('include_unsubscribe')->default(true);

            // Optional PDF attachment.
            $table->string('pdf_filename')->nullable();
            $table->string('pdf_path')->nullable();

            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('email_bodies');
    }
};
