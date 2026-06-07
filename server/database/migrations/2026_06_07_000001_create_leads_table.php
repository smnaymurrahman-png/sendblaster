<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * The uploaded email list (the recipients / "leads") for a team member.
     * Required per person: full name, email, address, gender. Phone optional.
     * Like the SMTP set, each day's list expires tonight so the previous
     * day's list falls away automatically when the access code expires.
     */
    public function up(): void
    {
        Schema::create('leads', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')->constrained()->cascadeOnDelete();

            $table->string('full_name');
            $table->string('email');
            $table->string('address');
            $table->string('gender');
            $table->string('phone')->nullable();

            // Nightly cut-off, matching the access code.
            $table->timestamp('expires_at');

            $table->timestamps();

            $table->index(['user_id', 'expires_at']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('leads');
    }
};
