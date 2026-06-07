<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * How many emails this sender has sent today. Used to enforce a daily
     * per-sender limit (respecting provider caps). Resets with the daily data.
     */
    public function up(): void
    {
        Schema::table('smtp_accounts', function (Blueprint $table) {
            $table->unsignedInteger('sent_today')->default(0)->after('password');
        });
    }

    public function down(): void
    {
        Schema::table('smtp_accounts', function (Blueprint $table) {
            $table->dropColumn('sent_today');
        });
    }
};
