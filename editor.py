# ===========================================================
# IMPORTS
# ===========================================================
from textual.app import App
from textual.widgets import Header, Footer, TextArea, Input, Button, Label
from textual.screen import ModalScreen
from textual.containers import Vertical


# ===========================================================
# TELAS MODAIS
# ===========================================================
class SaveAsScreen(ModalScreen):
    def compose(self):
        yield Vertical(
            Label("Salvar como:"),
            Input(placeholder="nome_do_arquivo.txt", id="filename_input"),
            Button("Confirmar", id="confirm_btn"),
        )

    def on_button_pressed(self, event):
        nome = self.query_one("#filename_input", Input).value
        self.dismiss(nome)  # devolve o valor pra quem chamou a modal


class OpenFileScreen(ModalScreen):
    def compose(self):
        yield Vertical(
            Label("Abrir arquivo:"),
            Input(placeholder="nome_do_arquivo.txt", id="filename_input"),
            Button("Confirmar", id="confirm_btn"),
        )

    def on_button_pressed(self, event):
        nome = self.query_one("#filename_input", Input).value
        self.dismiss(nome)


class ConfirmQuitScreen(ModalScreen):
    def compose(self):
        yield Vertical(
            Label("Você tem alterações não salvas."),
            Label("Deseja realmente sair?"),
            Button("Sim", id="yes_btn"),
            Button("Não", id="no_btn"),
        )

    def on_button_pressed(self, event):
        self.dismiss(event.button.id == "yes_btn")


# ===========================================================
# APP PRINCIPAL
# ===========================================================
class EditorApp(App):

    # -------------------------------------------------------
    # ATALHOS DE TECLADO
    # (tecla, nome da action, texto exibido no footer)
    # -------------------------------------------------------
    BINDINGS = [
        ("ctrl+s", "save", "Salvar"),
        ("ctrl+a", "save_as", "Salvar Como"),
        ("ctrl+o", "open", "Abrir"),
        ("ctrl+q", "quit_app", "Sair"),
    ]

    # -------------------------------------------------------
    # ESTADO DA APLICAÇÃO
    # -------------------------------------------------------
    def __init__(self):
        super().__init__()
        self.current_file = None  # caminho do arquivo aberto (None = novo)
        self.unsaved_changes = False  # controla o "*" no título
        self.update_title()

    def update_title(self):
        nome = self.current_file if self.current_file else "Novo Arquivo"
        marcador = "*" if self.unsaved_changes else ""
        self.title = f"Editor TUI | {nome}{marcador}"

    # -------------------------------------------------------
    # MONTAGEM DA INTERFACE (TUI)
    # -------------------------------------------------------
    def compose(self):
        yield Header()
        yield TextArea(id="editor")
        yield Footer()

    # -------------------------------------------------------
    # EVENTOS
    # -------------------------------------------------------
    def on_text_area_changed(self, event):
        self.unsaved_changes = True
        self.update_title()

    # -------------------------------------------------------
    # AÇÕES: ARQUIVO
    # -------------------------------------------------------
    def action_save(self):
        if self.current_file is None:
            self.action_save_as()
            return
        texto = self.query_one("#editor", TextArea).text
        with open(self.current_file, "w", encoding="utf-8") as f:
            f.write(texto)
        self.unsaved_changes = False
        self.update_title()

    def action_save_as(self):
        def callback(nome_arquivo):
            if nome_arquivo:
                self.current_file = nome_arquivo
                self.action_save()  # já chama update_title() internamente

        self.push_screen(SaveAsScreen(), callback)

    def action_open(self):
        def callback(nome_arquivo):
            if not nome_arquivo:
                return
            try:
                with open(nome_arquivo, "r", encoding="utf-8") as f:
                    conteudo = f.read()
            except FileNotFoundError:
                self.notify(
                    f"Arquivo '{nome_arquivo}' não encontrado.", severity="error"
                )
                return
            self.query_one("#editor", TextArea).text = conteudo
            self.current_file = nome_arquivo
            self.unsaved_changes = (
                False  # depois de setar .text, senão o evento reseta pra True
            )
            self.update_title()

        self.push_screen(OpenFileScreen(), callback)

    # -------------------------------------------------------
    # AÇÕES: SAÍDA
    # -------------------------------------------------------
    def action_quit_app(self):
        if not self.unsaved_changes:
            self.exit()
            return

        def callback(confirmou):
            if confirmou:
                self.exit()

        self.push_screen(ConfirmQuitScreen(), callback)


# ===========================================================
# EXECUÇÃO
# ===========================================================
if __name__ == "__main__":
    app = EditorApp()
    app.run()
