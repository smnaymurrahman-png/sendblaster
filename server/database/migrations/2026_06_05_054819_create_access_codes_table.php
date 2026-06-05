<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::create('access_codes', function (Blueprint $table) {
            $table->id();

            // The team member this code lets in. If the user is deleted,
            // their codes are removed too.
            $table->foreignId('user_id')->constrained()->cascadeOnDelete();

            // The actual code value (e.g. "483920").
            $table->string('code');

            // Which admin/manager generated this code (kept for the audit log).
            // Stays as NULL if that admin is ever removed.
            $table->foreignId('issued_by')->nullable()->constrained('users')->nullOnDelete();

            // When this code stops working (the nightly cut-off).
            $table->timestamp('expires_at');

            // When it was last used to log in. NULL until first used.
            $table->timestamp('used_at')->nullable();

            $table->timestamps();

            // Fast lookups when a login checks "is this code valid for this user?"
            $table->index(['user_id', 'code']);
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('access_codes');
    }
};
