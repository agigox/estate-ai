export const documents = [
  { filename: "01-versailles-appartement.pdf", name: "Appartement à Versailles" },
  { filename: "02-sartrouville-maison.pdf", name: "Maison à Sartrouville" },
  { filename: "03-poissy-studio.pdf", name: "Studio à Poissy" },
  { filename: "04-saint-germain-appartement.pdf", name: "Appartement à Saint-Germain-en-Laye" },
] as const;

export type DocumentRequest = { question: string; filename: string };
export type DocumentAnswer = {
  answer: string;
  retrieved_passages: { filename: string; page: number; text: string }[];
};
export const missingInformation = "Je ne trouve pas cette information dans les extraits fournis.";
const record = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null && !Array.isArray(value);

export function isDocumentRequest(value: unknown): value is DocumentRequest {
  return record(value) && Object.keys(value).length === 2 &&
    typeof value.question === "string" && value.question.trim().length > 0 &&
    Array.from(value.question).length <= 1000 && typeof value.filename === "string" &&
    documents.some(document => document.filename === value.filename);
}

export function isDocumentAnswer(value: unknown, filename: string): value is DocumentAnswer {
  return record(value) && typeof value.answer === "string" && value.answer.trim().length > 0 &&
    Array.isArray(value.retrieved_passages) && value.retrieved_passages.length <= 3 &&
    // No-evidence replies must be abstentions, never unsupported factual answers.
    (value.retrieved_passages.length > 0 || value.answer.includes(missingInformation)) &&
    value.retrieved_passages.every(p => record(p) && p.filename === filename &&
      Number.isSafeInteger(p.page) && Number(p.page) >= 1 &&
      typeof p.text === "string" && p.text.trim().length > 0);
}
