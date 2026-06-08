<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Campaigns become user-created: a sending limit (1–350), a chosen subject,
     * and one or more templates. (Range stays in lead_start/lead_end; account in
     * smtp_account_id.)
     */
    public function up(): void
    {
        Schema::table('campaigns', function (Blueprint $table) {
            $table->unsignedInteger('email_limit')->default(100)->after('number');
            $table->foreignId('subject_id')->nullable()->after('smtp_account_id')
                ->constrained('subjects')->nullOnDelete();
            $table->json('template_ids')->nullable()->after('subject_id');
        });
    }

    public function down(): void
    {
        Schema::table('campaigns', function (Blueprint $table) {
            $table->dropConstrainedForeignId('subject_id');
            $table->dropColumn(['email_limit', 'template_ids']);
        });
    }
};
