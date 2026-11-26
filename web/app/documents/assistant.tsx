"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { documents, isDocumentAnswer, missingInformation, type DocumentAnswer } from "../../lib/documents";
import { errorCode } from "../../lib/prediction";
import styles from "./documents.module.css";

export default function Assistant() {
  const [filename, setFilename] = useState("");
  const [question, setQuestion] = useState("");
  const [pending, setPending] = useState(false);
  const [answer, setAnswer] = useState<DocumentAnswer | null>(null);
  const [error, setError] = useState("");
  const questionRef = useRef<HTMLTextAreaElement>(null);
  const resultRef = useRef<HTMLElement>(null);
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  useEffect(() => { if (answer || error) resultRef.current?.focus(); }, [answer, error]);

  function clearResult() { setAnswer(null); setError(""); }
  async function ask(event?: FormEvent) {
    event?.preventDefault();
    if (active.current) return;
    if (!filename || !question.trim()) { setError("invalid_input"); questionRef.current?.focus(); return; }
    clearResult();
    setPending(true);
    const controller = new AbortController();
    active.current = controller;
    const timeout = setTimeout(() => controller.abort(), 140_000);
    try {
      const response = await fetch("/api/documents/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, filename }), signal: controller.signal,
      });
      const body: unknown = await response.json();
      if (!response.ok) { setError(errorCode(body) || "document_assistant_unavailable"); return; }
      if (!isDocumentAnswer(body, filename)) { setError("document_assistant_unavailable"); return; }
      setAnswer(body);
    } catch { setError("document_assistant_unavailable"); }
    finally { clearTimeout(timeout); active.current = null; setPending(false); }
  }
  const missing = answer?.answer.includes(missingInformation);
  const invalid = error === "invalid_input" || error === "unknown_document";
  const unavailable = error === "document_unavailable";

  return <>
    <form className={styles.panel} onSubmit={ask} aria-labelledby="question-title">
      <h2 id="question-title">Votre document et votre question</h2>
      <fieldset disabled={pending}>
        <div className={styles.field}>
          <label htmlFor="document">Document immobilier</label>
          <p id="document-hint" className="muted">La réponse porte uniquement sur le document choisi.</p>
          <select id="document" required value={filename} aria-describedby="document-hint" onChange={e => { setFilename(e.target.value); clearResult(); }}>
            <option value="">Choisir un document</option>
            {documents.map(document => <option key={document.filename} value={document.filename}>{document.name}</option>)}
          </select>
        </div>
        <div className={styles.field}>
          <label htmlFor="question">Votre question</label>
          <p id="question-hint" className="muted">1 000 caractères maximum</p>
          <textarea ref={questionRef} id="question" required maxLength={1000} rows={3} value={question}
            placeholder="Ex. : Quel est le chauffage de ce bien ?" aria-describedby="question-hint" aria-invalid={invalid || undefined}
            onChange={e => { setQuestion(e.target.value); clearResult(); }} />
        </div>
        <button className="primary-button" disabled={pending || !filename || !question.trim()} type="submit">
          {pending ? "Recherche en cours…" : "Poser la question"}
        </button>
      </fieldset>
    </form>
    <div role="status" aria-live="polite" className={pending ? undefined : "sr-only"}>
      {pending && <section className={styles.panel}><h2>Recherche en cours</h2><p>Nous consultons le document sélectionné. Votre réponse apparaîtra ici.</p></section>}
    </div>
    {!pending && !answer && !error && <section className={styles.panel}>
      <h2>Votre réponse apparaîtra ici</h2>
      <p className="muted">Choisissez un document puis posez votre question. Si l’information manque, nous vous le dirons.</p>
    </section>}
    {error && <section ref={resultRef} tabIndex={-1} role="alert" aria-labelledby="error-title" className={styles.panel}>
      <h2 id="error-title">{invalid ? "Vérifiez votre question et votre document" : unavailable ? "Document indisponible" : "Réponse indisponible"}</h2>
      <p>{invalid ? "Choisissez un document et écrivez une question contenant au moins un caractère autre qu’un espace." : unavailable ? "Le document sélectionné ne peut pas être consulté. Choisissez un autre document ou réessayez plus tard." : "Le service est momentanément indisponible. Votre document et votre question sont conservés."}</p>
      <button type="button" className="primary-button" onClick={() => invalid ? questionRef.current?.focus() : void ask()}>{invalid ? "Modifier la question" : "Réessayer"}</button>
    </section>}
    {answer && <section ref={resultRef} tabIndex={-1} aria-labelledby="answer-title" className={styles.panel}>
      <h2 id="answer-title">{missing ? "Information non trouvée" : "Réponse"}</h2>
      <p className={styles.answer}>{answer.answer}</p>
      {answer.retrieved_passages.map((passage, index) => <article className={styles.passage} key={`${passage.page}-${index}`}>
        <h3>Passage utilisé {answer.retrieved_passages.length > 1 ? index + 1 : ""}</h3>
        <p className={styles.source}>{passage.filename} · page {passage.page}</p>
        <blockquote>{passage.text}</blockquote>
      </article>)}
      {missing && <button type="button" className="primary-button" onClick={() => questionRef.current?.focus()}>Reformuler la question</button>}
      <p className={styles.disclaimer}>Vérifiez les passages : la réponse générée peut contenir des erreurs.</p>
    </section>}
  </>;
}
