<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Template;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

class TemplateController extends Controller
{
    /** List the user's saved templates (newest first). */
    public function index(Request $request): JsonResponse
    {
        $templates = Template::where('user_id', $request->user()->id)
            ->orderByDesc('updated_at')
            ->get()
            ->map(fn (Template $t) => [
                'id' => $t->id,
                'name' => $t->name,
                'format' => $t->format,
                'body' => $t->body,
                'updated_at' => $t->updated_at->toDateString(),
            ]);

        return response()->json(['templates' => $templates]);
    }

    /** Create a new template. */
    public function store(Request $request): JsonResponse
    {
        $data = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'format' => ['required', 'in:html,text'],
            'body' => ['nullable', 'string'],
        ]);
        $data['user_id'] = $request->user()->id;
        $template = Template::create($data);

        return response()->json(['message' => 'Template saved.', 'id' => $template->id], 201);
    }

    /** Update an existing template (owner only). */
    public function update(Request $request, int $id): JsonResponse
    {
        $template = Template::where('id', $id)
            ->where('user_id', $request->user()->id)->first();
        if (! $template) {
            return response()->json(['message' => 'Template not found.'], 404);
        }
        $data = $request->validate([
            'name' => ['required', 'string', 'max:255'],
            'format' => ['required', 'in:html,text'],
            'body' => ['nullable', 'string'],
        ]);
        $template->update($data);

        return response()->json(['message' => 'Template updated.', 'id' => $template->id]);
    }

    /** Delete a template (owner only). */
    public function destroy(Request $request, int $id): JsonResponse
    {
        $template = Template::where('id', $id)
            ->where('user_id', $request->user()->id)->first();
        if (! $template) {
            return response()->json(['message' => 'Template not found.'], 404);
        }
        $template->delete();

        return response()->json(['message' => 'Template deleted.']);
    }
}
