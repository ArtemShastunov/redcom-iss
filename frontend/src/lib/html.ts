export function stripHtml(html: string | null | undefined): string {
  if (!html) return "";
  
  // Если это обычный текст без тегов — возвращаем как есть
  if (!/<[a-zA-Z/][^>]*>/.test(html)) {
    return html;
  }

  // Заменяем переносы строк и параграфы на пробелы/переносы
  let text = html
    .replace(/<br\s*\/?>/gi, " ")
    .replace(/<\/p\s*>/gi, " ")
    .replace(/<[^>]+>/g, "");

  // Декодируем базовые HTML-сущности (если они есть)
  text = text
    .replace(/&nbsp;/g, " ")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&")
    .replace(/&quot;/g, '"');

  return text.replace(/\s+/g, " ").trim();
}