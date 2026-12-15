"""AI Text Provenance Auditor by Jair Lima: interface gráfica."""

from __future__ import annotations

import multiprocessing
from pathlib import Path
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app import PRODUCT_NAME, __version__
from app.audit.chain import audit, external_block_reason
from app.audit.pdf import STATUS_PT, render_pdf
from app.audit.sign import serialize, verify_report
from app.audit.timestamp import TimestampError, add_timestamp
from app.ingest.extract import MEDIA_TYPES, SUPPORTED_SUFFIXES, IngestError, from_file, from_text


class AuditorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(PRODUCT_NAME)
        self.geometry("900x700")
        self.minsize(720, 560)
        self.report: dict | None = None
        self.file_path: Path | None = None
        self._outcome: tuple[str, object] | None = None
        self.use_mistral = tk.BooleanVar(value=False)
        self.use_timestamp = tk.BooleanVar(value=False)
        self.source = tk.StringVar(value="Texto colado abaixo")
        self._build()

    def _build(self) -> None:
        frame = ttk.Frame(self, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=PRODUCT_NAME, font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(
            frame, text=f"Marcas verificáveis e cadeia de auditoria. Não julga autoria pelo estilo. v{__version__}"
        ).pack(anchor="w", pady=(0, 8))

        bar = ttk.Frame(frame)
        bar.pack(fill="x")
        ttk.Button(bar, text="Abrir arquivo...", command=self.choose_file).pack(side="left")
        ttk.Button(bar, text="Limpar", command=self.clear).pack(side="left", padx=6)
        ttk.Label(bar, textvariable=self.source).pack(side="left", padx=8)

        self.input = tk.Text(frame, height=12, wrap="word", font=("Segoe UI", 10), undo=True)
        self.input.pack(fill="both", expand=True, pady=8)

        ttk.Checkbutton(
            frame,
            text="Consultar o detector oficial da Mistral (ENVIA o texto ou arquivo para a Mistral)",
            variable=self.use_mistral,
        ).pack(anchor="w")
        ttk.Checkbutton(
            frame,
            text="Carimbo de tempo de terceiro (envia só um hash ao Sigstore)",
            variable=self.use_timestamp,
        ).pack(anchor="w")

        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=8)
        self.verify_button = ttk.Button(actions, text="Verificar", command=self.verify)
        self.verify_button.pack(side="left")
        self.json_button = ttk.Button(actions, text="Salvar JSON assinado...", command=self.save_json, state="disabled")
        self.json_button.pack(side="left", padx=6)
        self.pdf_button = ttk.Button(actions, text="Salvar PDF...", command=self.save_pdf, state="disabled")
        self.pdf_button.pack(side="left")
        ttk.Button(actions, text="Conferir relatório...", command=self.check_report).pack(side="right")

        self.output = tk.Text(frame, height=14, wrap="word", font=("Segoe UI", 10), state="disabled")
        self.output.pack(fill="both", expand=True)

    def show(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _forget_report(self) -> None:
        self.report = None
        self.json_button.configure(state="disabled")
        self.pdf_button.configure(state="disabled")

    def choose_file(self) -> None:
        documents = " ".join(f"*{s}" for s in SUPPORTED_SUFFIXES)
        media = " ".join(f"*{s}" for s in MEDIA_TYPES)
        chosen = filedialog.askopenfilename(
            filetypes=[("Documentos", documents), ("Imagem, áudio e vídeo", media)]
        )
        if chosen:
            self.load_file(Path(chosen))

    def load_file(self, path: Path) -> None:
        self.file_path = path
        self.source.set(f"Arquivo: {path.name}")
        self.input.delete("1.0", "end")
        self.input.configure(state="disabled", background="#eeeeee")
        self._forget_report()
        self.show("")

    def clear(self) -> None:
        self.file_path = None
        self.source.set("Texto colado abaixo")
        self.input.configure(state="normal", background="white")
        self.input.delete("1.0", "end")
        self._forget_report()
        self.show("")

    def verify(self) -> None:
        external: tuple[str, ...] = ()
        if self.use_mistral.get():
            reason = external_block_reason(require_environment=False)
            if reason:
                messagebox.showwarning(PRODUCT_NAME, f"Envio externo {reason}.")
                return
            if not messagebox.askyesno(
                PRODUCT_NAME,
                "O texto ou arquivo será ENVIADO à Mistral.\n\nNão envie dados confidenciais, da igreja ou de contabilidade.\n\nContinuar?",
            ):
                return
            external = ("mistral",)
        path = self.file_path
        text = self.input.get("1.0", "end-1c")
        self._forget_report()
        self.verify_button.configure(state="disabled")
        self.show("Verificando...")
        self._outcome = None
        stamp = self.use_timestamp.get()

        def work() -> None:
            try:
                document = from_file(path) if path else from_text(text)
                report = audit(document, external, require_environment=False)
                if stamp:
                    try:
                        report = add_timestamp(report)
                    except TimestampError as error:
                        report_warning = f"SEM carimbo de tempo: {error}\n\n"
                        self._outcome = ("ok", report, report_warning)
                        return
                self._outcome = ("ok", report)
            except (IngestError, OSError, ValueError) as error:
                self._outcome = ("error", str(error))
            except Exception as error:  # a janela nunca pode ficar presa em "Verificando..."
                self._outcome = ("error", f"Falha inesperada ({type(error).__name__})")

        threading.Thread(target=work, daemon=True).start()
        self.after(100, self._poll)

    def _poll(self) -> None:
        # O Tkinter só pode ser tocado pela thread principal.
        if self._outcome is None:
            self.after(100, self._poll)
            return
        kind, value, *warning = self._outcome
        self.verify_button.configure(state="normal")
        if kind == "error":
            self.show(f"Erro: {value}")
            return
        self.report = value  # type: ignore[assignment]
        self.json_button.configure(state="normal")
        self.pdf_button.configure(state="normal")
        self.show("".join(warning) + summary(self.report))

    def _save(self, extension: str, label: str, content: bytes) -> None:
        chosen = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[(label, f"*{extension}")],
            initialfile=f"auditoria-{self.report['request_id'][:8]}{extension}",
        )
        if not chosen:
            return
        if self.file_path and Path(chosen).resolve() == self.file_path.resolve():
            messagebox.showwarning(PRODUCT_NAME, "A saída não pode sobrescrever o arquivo analisado.")
            return
        try:
            Path(chosen).write_bytes(content)
        except OSError as error:
            messagebox.showerror(PRODUCT_NAME, f"Não foi possível salvar: {error}")

    def save_json(self) -> None:
        if self.report:
            self._save(".json", "Relatório JSON", serialize(self.report))

    def save_pdf(self) -> None:
        if self.report:
            self._save(".pdf", "Relatório PDF", render_pdf(self.report))

    def check_report(self) -> None:
        chosen = filedialog.askopenfilename(filetypes=[("Relatório JSON", "*.json")])
        if not chosen:
            return
        try:
            outcome = verify_report(Path(chosen).read_bytes())
        except (OSError, ValueError) as error:
            self.show(f"Erro: {error}")
            return
        stamped = outcome.get("timestamp")
        extra = f"\nCarimbo de tempo: {stamped}" if stamped else "\nSem carimbo de tempo de terceiro."
        self.show(f"{'OK' if outcome['valid'] else 'FALHA'}: {outcome['reason']}" + (extra if outcome["valid"] else ""))


def summary(report: dict) -> str:
    conclusion = report["conclusion"]
    lines = [conclusion["headline"], *conclusion["notes"], "", "Detectores:"]
    for d in report["detectors"]:
        reason = d["details"].get("reason")
        line = f"  [{d['evidence_level']}] {d['detector_id']}: {STATUS_PT.get(d['status'], d['status'])}"
        lines.append(f"{line} ({reason})" if reason else line)
    source = report["input"]
    lines += ["", f"SHA-256 do arquivo ou texto: {source['sha256_original']}"]
    stamp = report["integrity"].get("timestamp")
    if stamp:
        lines.append(f"Carimbo de tempo: {stamp['time']} ({stamp['authority']})")
    lines += ["", report["disclaimer"]]
    return "\n".join(lines)


def selftest(directory: Path) -> int:
    """Exercita o executável empacotado sem rede: ingestão, C2PA, assinatura e PDF."""
    directory.mkdir(parents=True, exist_ok=True)
    window = AuditorApp()
    window.withdraw()
    window.destroy()
    pdf = render_pdf(audit(from_text("Autoteste do executável.")))
    (directory / "selftest.pdf").write_bytes(pdf)
    report = audit(from_file(directory / "selftest.pdf"))
    (directory / "selftest.json").write_bytes(serialize(report))
    ok = verify_report((directory / "selftest.json").read_bytes())["valid"]
    c2pa = next(d for d in report["detectors"] if d["detector_id"] == "c2pa-local")
    (directory / "selftest.txt").write_text(f"assinatura={ok}\nc2pa={c2pa['status']}\n", encoding="utf-8")
    return 0 if ok and c2pa["status"] == "not_detected" else 1


def main() -> int:
    multiprocessing.freeze_support()
    if len(sys.argv) == 3 and sys.argv[1] == "--selftest":
        return selftest(Path(sys.argv[2]))
    AuditorApp().mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
