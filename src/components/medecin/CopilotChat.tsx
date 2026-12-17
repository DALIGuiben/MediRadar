"use client";
import { useState } from "react";
import { Bot, BookOpen, Send, ShieldCheck, TriangleAlert } from "lucide-react";
import { apiRequest } from "@/services/api";

type Source = { id: string; kind: string; title: string; excerpt: string; source_url?: string | null; organization?: string | null; publication_date?: string | null; assessed_at?: string | null; similarity?: number | null };
type Reply = { answer: string | null; available: boolean; reason?: string | null; citations: string[]; sources: Source[]; conversation_context: { medicine?: string | null; region?: string | null } };
type Message = { question: string; result?: Reply };

export function CopilotChat({ medicine: initialMedicine, region: initialRegion }: { medicine?: string; region?: string }) {
  const [medicine, setMedicine] = useState(initialMedicine ?? "");
  const [region, setRegion] = useState(initialRegion ?? "");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function ask(text = question) {
    if (text.trim().length < 3 || busy) return;
    setBusy(true); setError("");
    try {
      const result = await apiRequest<Reply>("/doctor/copilot/ask", "POST", { question: text.trim(), medicine: medicine || undefined, region: region || undefined });
      setMessages((items) => [...items, { question: text.trim(), result }]);
      setMedicine(result.conversation_context.medicine ?? medicine);
      setRegion(result.conversation_context.region ?? region);
      setQuestion("");
    } catch (e) { setError(e instanceof Error ? e.message : "Le service est indisponible. Réessayez."); }
    finally { setBusy(false); }
  }
  const suggestions = ["Quels indicateurs expliquent cette alerte ?", "Comment la disponibilité a-t-elle évolué ?", "Quelles sources sont disponibles ?", "Quelles informations vérifier avant d'envisager une alternative ?"];
  return <section className="copilot-page">
    <header className="copilot-heading"><div><span className="copilot-kicker"><Bot size={16}/> ASSISTANT IA · AIDE À LA DÉCISION</span><h1>MediRadar Copilot</h1><p>Un assistant d’aide à l’analyse des pénuries, fondé sur les données MediRadar et des sources vérifiées.</p></div><span className="copilot-safety"><ShieldCheck size={16}/> Réservé aux professionnels</span></header>
    <div className="copilot-context"><label>Médicament<input value={medicine} onChange={(e) => setMedicine(e.target.value)} placeholder="Ex. Metformine" /></label><label>Région suivie<input value={region} onChange={(e) => setRegion(e.target.value)} placeholder="Ex. Sousse" /></label><p>Les régions sont vérifiées par le serveur selon votre compte.</p></div>
    <div className="copilot-layout"><div className="copilot-chat">
      {!messages.length && <div className="copilot-empty"><span><Bot size={24}/></span><h2>Que souhaitez-vous examiner ?</h2><p>Posez une question sur les signaux de risque ou les références documentaires disponibles.</p><div className="copilot-suggestions">{suggestions.map((s) => <button key={s} onClick={() => void ask(s)}>{s}</button>)}</div></div>}
      <div className="copilot-messages">{messages.map((m, i) => <article key={`${i}-${m.question}`} className="copilot-exchange"><p className="copilot-question">{m.question}</p>{m.result?.answer ? <div className="copilot-answer">{m.result.answer.split(/\n+/).map((line, n) => <p key={n}>{line}</p>)}</div> : <p className="copilot-unavailable"><TriangleAlert size={17}/>{m.result?.reason}</p>}{!!m.result?.citations.length && <p className="copilot-cites">Sources citées : {m.result.citations.map((id) => m.result?.sources.find((s) => s.id === id)?.title).filter(Boolean).join(" · ")}</p>}
        {!!m.result?.sources.length && <div className="copilot-evidence"><h3><BookOpen size={17}/> Éléments consultés</h3>{m.result.sources.map((s) => <details key={s.id}><summary>{s.title}<span>{s.kind === "document" ? "Document vérifié" : "Donnée MediRadar"}</span></summary><p>{s.excerpt}</p><small>{s.organization}{s.publication_date ? ` · publié le ${s.publication_date}` : ""}{s.assessed_at ? ` · actualisé le ${new Date(s.assessed_at).toLocaleString("fr-FR")}` : ""}</small>{s.source_url && <a href={s.source_url} target="_blank" rel="noreferrer">Consulter la source</a>}</details>)}</div>}</article>)}</div>
      {error && <div role="alert" className="copilot-error">{error}<button onClick={() => void ask(messages.at(-1)?.question ?? question)}>Réessayer</button></div>}
      {busy && <p className="copilot-loading" role="status">Recherche des éléments de preuve…</p>}
      <form className="copilot-input" onSubmit={(e) => { e.preventDefault(); void ask(); }}><textarea value={question} onChange={(e) => setQuestion(e.target.value)} maxLength={1200} placeholder="Posez votre question…" aria-label="Votre question au Copilot" onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void ask(); } }} /><button disabled={busy || question.trim().length < 3} aria-label="Envoyer la question">{busy ? "Analyse…" : <><Send size={17}/> Envoyer</>}</button></form>
      <p className="copilot-disclaimer">Les résultats sont des éléments d’aide à la décision. Les indicateurs ne confirment pas à eux seuls une rupture et ne remplacent pas le jugement professionnel.</p>
    </div><aside className="copilot-side"><h2>Comment lire les réponses</h2><p><strong>Données MediRadar</strong><br/>Évaluations et agrégats opérationnels récents.</p><p><strong>Documents de référence</strong><br/>Passages issus des sources approuvées par un opérateur.</p><p><strong>Citations</strong><br/>Chaque réponse produite doit référencer les éléments consultés.</p><p className="copilot-side-note">Aucune substitution ou modification de prescription n’est effectuée.</p></aside></div>
  </section>;
}
