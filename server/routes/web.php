<?php

use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

// The clickable admin login screen (talks to POST /api/login).
Route::get('/login', function () {
    return view('login');
});

// Admin Home — the team page you land on after logging in (talks to GET /api/users).
Route::get('/admin', function () {
    return view('admin');
});
