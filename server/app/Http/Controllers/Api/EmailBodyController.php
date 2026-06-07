<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\EmailBody;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;

class EmailBodyController extends Controller
{
    /** The fixed unsubscribe line added to the body when enabled. */
    public const UNSUBSCRIBE_TEXT = 'You may unsubscribe to stop receiving our emails.';

    /**
     * Return the logged-in user's saved draft (or sensible empty defaults).
     */
    public function show(Request $request): JsonResponse
    {
        $draft = EmailBody::where('user_id', $request->user()->id)->first();

        return response()->json([
            'subject' => $draft->subject ?? '',
            'body' => $draft->body ?? '',
            'format' => $draft->format ?? 'html',
            'include_unsubscribe' => $draft ? $draft->include_unsubscribe : true,
            'pdf_filename' => $draft->pdf_filename ?? null,
            'unsubscribe_text' => self::UNSUBSCRIBE_TEXT,
        ]);
    }

    /**
     * Create or update the user's draft. Accepts an optional PDF upload
     * (multipart) and a remove_pdf flag to detach the current one.
     */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'subject' => ['nullable', 'string', 'max:255'],
            'body' => ['nullable', 'string'],
            'format' => ['required', 'in:html,text'],
            'include_unsubscribe' => ['required', 'boolean'],
            'pdf' => ['nullable', 'file', 'mimes:pdf', 'max:10240'], // up to 10 MB
            'remove_pdf' => ['nullable', 'boolean'],
        ]);

        $user = $request->user();

        $draft = EmailBody::firstOrNew(['user_id' => $user->id]);
        $draft->subject = $data['subject'] ?? null;
        $draft->body = $data['body'] ?? null;
        $draft->format = $data['format'];
        $draft->include_unsubscribe = $data['include_unsubscribe'];

        // Handle the PDF: a new upload replaces any old one; remove_pdf clears it.
        if ($request->hasFile('pdf')) {
            if ($draft->pdf_path) {
                Storage::delete($draft->pdf_path);
            }
            $stored = $request->file('pdf')->storeAs(
                'email-attachments',
                $user->id . '.pdf'
            );
            $draft->pdf_path = $stored;
            $draft->pdf_filename = $request->file('pdf')->getClientOriginalName();
        } elseif (! empty($data['remove_pdf'])) {
            if ($draft->pdf_path) {
                Storage::delete($draft->pdf_path);
            }
            $draft->pdf_path = null;
            $draft->pdf_filename = null;
        }

        $draft->save();

        return response()->json([
            'message' => 'Email body saved.',
            'pdf_filename' => $draft->pdf_filename,
        ], 200);
    }

    /**
     * Download the saved PDF attachment (owner only) so the app can attach it
     * to outgoing emails.
     */
    public function pdf(Request $request)
    {
        $draft = EmailBody::where('user_id', $request->user()->id)->first();

        if (! $draft || ! $draft->pdf_path || ! Storage::exists($draft->pdf_path)) {
            return response()->json(['message' => 'No PDF attached.'], 404);
        }

        return response(Storage::get($draft->pdf_path), 200, [
            'Content-Type' => 'application/pdf',
            'Content-Disposition' => 'attachment; filename="' . $draft->pdf_filename . '"',
        ]);
    }
}
