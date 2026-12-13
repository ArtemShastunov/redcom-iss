import { Color } from "@tiptap/extension-color";
import { TextStyle } from "@tiptap/extension-text-style";
import { EditorContent, useEditor } from "@tiptap/react";
import { StarterKit } from "@tiptap/starter-kit";
import { useState } from "react";

const COLORS: { value: string; label: string }[] = [
  { value: "#dc2626", label: "Ошибка / плохо" },
  { value: "#ea580c", label: "Внимание" },
  { value: "#ca8a04", label: "Примечание" },
  { value: "#16a34a", label: "Хорошо" },
  { value: "#2563eb", label: "Информация" },
  { value: "#9333ea", label: "Вопрос" },
  { value: "#475569", label: "Отступление" },
];

const HTML_TAG_RE = /^<[a-zA-Z][^>]*>/;

function toHtml(value: string | null | undefined): string {
  if (!value) return "";
  if (HTML_TAG_RE.test(value.trimStart())) return value;
  return "<p>" + value.replace(/\r?\n/g, "<br>") + "</p>";
}

function fromHtml(html: string): string {
  return html === "<p></p>" ? "" : html;
}

export default function RichTextArea({
  value,
  onChange,
  minHeight = "3rem",
}: {
  value: string;
  onChange: (v: string) => void;
  minHeight?: string;
}) {
  const [focused, setFocused] = useState(false);

  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: false,
        bold: false,
        italic: false,
        strike: false,
        code: false,
        codeBlock: false,
        blockquote: false,
        bulletList: false,
        orderedList: false,
        listItem: false,
        horizontalRule: false,
      }),
      TextStyle,
      Color,
    ],
    content: toHtml(value),
    onUpdate: ({ editor }) => onChange(fromHtml(editor.getHTML())),
    onFocus: () => setFocused(true),
    onBlur: () => setFocused(false),
    editorProps: {
      attributes: {
        class:
          "outline-none focus:outline-none whitespace-pre-wrap break-words",
      },
    },
  });

  if (!editor) return null;

  return (
    <div className="mt-1">
      <div
        className="rounded border border-slate-300 px-2 py-1.5 text-sm focus-within:border-slate-500"
        style={{ minHeight }}
      >
        <EditorContent editor={editor} />
      </div>
      {focused && (
        <div className="mt-1 flex items-center gap-1.5">
          <span className="text-xs text-slate-500 mr-1">Цвет:</span>
          {COLORS.map((c) => (
            <button
              key={c.value}
              type="button"
              title={c.label}
              aria-label={c.label}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() =>
                editor.chain().focus().setColor(c.value).run()
              }
              className="h-4 w-4 rounded border border-slate-300 hover:scale-110 transition-transform"
              style={{ backgroundColor: c.value }}
            />
          ))}
          <button
            type="button"
            onMouseDown={(e) => e.preventDefault()}
            onClick={() => editor.chain().focus().unsetColor().run()}
            className="ml-1 text-xs text-slate-500 underline hover:text-slate-700"
          >
            сброс
          </button>
        </div>
      )}
    </div>
  );
}