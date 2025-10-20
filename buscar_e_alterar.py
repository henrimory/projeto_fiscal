import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import json  # Para suporte a JSON
import csv  # Para suporte melhor a CSV (built-in)
import io  # Para StringIO no CSV

class EditorReferencias:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Referências em TXT - HENRIQUE OLIVEIRA Ver.1")
        self.root.geometry("920x720")
        
        self.arquivo_path = None
        self.conteudo = ""
        self.encoding_usado = None
        self.preferir_utf8 = tk.BooleanVar(value=True)
        
        # Interface
        self.criar_interface()
    
    def criar_interface(self):
        # Botão para upload do arquivo
        btn_upload = tk.Button(self.root, text="Upload Arquivo TXT", command=self.upload_arquivo)
        btn_upload.pack(pady=10)
        
        # Labels e entradas para busca e substituição
        tk.Label(self.root, text="Referência a buscar (case-insensitive):").pack()
        self.entry_busca = tk.Entry(self.root, width=50)
        self.entry_busca.pack(pady=5)
        
        tk.Label(self.root, text="Nova referência (deixe vazio para apenas buscar):").pack()
        self.entry_nova = tk.Entry(self.root, width=50)
        self.entry_nova.pack(pady=5)
        
        # Frame para botões Buscar/Substituir, Salvar e Checkbox UTF-8
        acoes_frame = tk.Frame(self.root)
        acoes_frame.pack(pady=10)
        
        self.btn_processar = tk.Button(acoes_frame, text="Buscar/Substituir", command=self.buscar_substituir)
        self.btn_processar.pack(side=tk.LEFT, padx=5)
        
        self.btn_salvar = tk.Button(acoes_frame, text="Salvar (Original)", command=self.salvar_arquivo, state=tk.DISABLED)
        self.btn_salvar.pack(side=tk.LEFT, padx=5)
        
        # Checkbox para preferência UTF-8
        self.checkbox_utf8 = tk.Checkbutton(acoes_frame, text="Salvar em UTF-8 (preferência)", variable=self.preferir_utf8)
        self.checkbox_utf8.pack(side=tk.LEFT, padx=10)
        
        # Botão Salvar Como abaixo
        self.btn_salvar_como = tk.Button(self.root, text="Salvar Como (Diversos Formatos)", command=self.salvar_como, state=tk.DISABLED)
        self.btn_salvar_como.pack(pady=5)
        
        # Área de texto para mostrar o conteúdo
        tk.Label(self.root, text="Conteúdo do arquivo (ocorrências destacadas em amarelo/vermelho):").pack()
        self.text_area = scrolledtext.ScrolledText(self.root, width=80, height=25)
        self.text_area.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
    
    def ler_arquivo_com_encoding(self, path):
        """Tenta ler o arquivo com diferentes encodings comuns."""
        encodings = ['utf-8', 'cp1252', 'iso-8859-1', 'latin-1']
        
        for enc in encodings:
            try:
                with open(path, 'r', encoding=enc) as file:
                    conteudo = file.read()
                return conteudo, enc
            except UnicodeDecodeError:
                continue
            except Exception:
                continue
        
        raise ValueError("Não foi possível ler o arquivo com encodings comuns. Tente converter o TXT para UTF-8.")
    
    def obter_encoding_para_salvar(self):
        """Retorna o encoding baseado na preferência."""
        return 'utf-8' if self.preferir_utf8.get() else self.encoding_usado
    
    def upload_arquivo(self):
        self.arquivo_path = filedialog.askopenfilename(
            title="Selecione o arquivo TXT",
            filetypes=[("Arquivos TXT", "*.txt")]
        )
        if self.arquivo_path:
            try:
                self.conteudo, self.encoding_usado = self.ler_arquivo_com_encoding(self.arquivo_path)
                self.remover_destaques()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, self.conteudo)
                
                # Habilita botões
                self.btn_salvar.config(state=tk.NORMAL)
                self.btn_salvar_como.config(state=tk.NORMAL)
                self.btn_processar.config(state=tk.NORMAL)
                
                self.preferir_utf8.set(True)
                
                messagebox.showinfo("Sucesso", f"Arquivo carregado: {os.path.basename(self.arquivo_path)}\nEncoding original: {self.encoding_usado}\n\nTeste 'Salvar Como'!")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar: {str(e)}")
    
    def buscar_substituir(self):
        if not self.arquivo_path:
            messagebox.showwarning("Aviso", "Carregue um arquivo primeiro!")
            return
        
        busca = self.entry_busca.get().strip()
        nova = self.entry_nova.get().strip()
        
        if not busca:
            messagebox.showwarning("Aviso", "Digite a referência a buscar!")
            return
        
        self.remover_destaques()
        
        if not nova:
            self.realizar_busca(busca)
        else:
            self.realizar_substituicao(busca, nova)
    
    def realizar_busca(self, busca):
        posicao = 1.0
        count = 0
        while True:
            posicao = self.text_area.search(busca, posicao, stopindex=tk.END, nocase=True)
            if not posicao:
                break
            fim = f"{posicao}+{len(busca)}c"
            self.text_area.tag_add("destaque", posicao, fim)
            self.text_area.tag_config("destaque", background="yellow", foreground="red", font=("Arial", 10, "bold"))
            count += 1
            posicao = fim
        
        if count > 0:
            self.text_area.see("1.0")
            messagebox.showinfo("Busca Concluída", f"Encontradas {count} ocorrências de '{busca}' (case-insensitive).")
        else:
            messagebox.showinfo("Busca Concluída", f"Nenhuma ocorrência encontrada.")
    
    def realizar_substituicao(self, busca, nova):
        self.conteudo = self.conteudo.replace(busca, nova)
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, self.conteudo)
        count = self.conteudo.count(nova)
        messagebox.showinfo("Substituição Concluída", f"Alteradas {count} ocorrências de '{busca}' para '{nova}'.")
    
    def remover_destaques(self):
        self.text_area.tag_remove("destaque", 1.0, tk.END)
        self.text_area.tag_config("destaque", background="", foreground="", font="")
    
    def preparar_conteudo_para_formato(self, path):
        """Prepara conteúdo com formatação melhorada para o formato, com fallback."""
        extensao = os.path.splitext(path)[1].lower()
        linhas = [linha.strip() for linha in self.conteudo.split('\n') if linha.strip()]
        
        print(f"[DEBUG] Formatação para {extensao} iniciada. Linhas: {len(linhas)}")  # Debug
        
        try:
            if extensao == '.csv':
                print("[DEBUG] Processando CSV...")  # Debug
                dados_csv = []
                for linha in linhas:
                    if ':' in linha:
                        try:
                            chave, valor = linha.split(':', 1)
                            dados_csv.append([chave.strip(), valor.strip()])
                        except:
                            dados_csv.append([linha])  # Fallback se split falhar
                    else:
                        dados_csv.append([linha])
                # Gera CSV em memória
                csv_conteudo = io.StringIO()
                writer = csv.writer(csv_conteudo)
                writer.writerows(dados_csv)
                resultado = csv_conteudo.getvalue()
                print(f"[DEBUG] CSV gerado: {len(resultado)} chars")  # Debug
                return resultado
            
            elif extensao == '.json':
                print("[DEBUG] Processando JSON...")  # Debug
                dados_json = []
                for linha in linhas:
                    if ':' in linha:
                        try:
                            chave, valor = linha.split(':', 1)
                            dados_json.append({chave.strip(): valor.strip()})
                        except:
                            dados_json.append({"linha": linha})
                    else:
                        dados_json.append({"linha": linha})
                resultado = json.dumps(dados_json, indent=4, ensure_ascii=False)
                print(f"[DEBUG] JSON gerado: {len(resultado)} chars")  # Debug
                return resultado
            
            else:
                print("[DEBUG] Formato TXT/outros: texto plano")  # Debug
                return self.conteudo  # Texto plano
        
        except Exception as e:
            print(f"[DEBUG] Erro na formatação {extensao}: {str(e)}. Fallback para texto plano.")  # Debug
            return self.conteudo  # Fallback seguro
    
    def salvar_arquivo(self):
        if not self.arquivo_path:
            messagebox.showwarning("Aviso", "Carregue um arquivo primeiro!")
            return
        
        enc = self.obter_encoding_para_salvar()
        try:
            with open(self.arquivo_path, 'w', encoding=enc) as file:
                file.write(self.conteudo)
            print(f"[DEBUG] Salvo original: {self.arquivo_path} em {enc}")
            messagebox.showinfo("Sucesso", f"Arquivo salvo: {os.path.basename(self.arquivo_path)}\nEncoding: {enc}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")
    
    def salvar_como(self):
        if not self.arquivo_path:
            messagebox.showwarning("Aviso", "Carregue um arquivo primeiro!")
            return
        
        nome_base = os.path.splitext(os.path.basename(self.arquivo_path))[0] + "_formatado"
        novo_path = filedialog.asksaveasfilename(
            title="Salvar Como (Escolha Formato)",
            defaultextension=".txt",
            filetypes=[
                ("TXT", "*.txt"),
                ("CSV", "*.csv"),
                ("JSON", "*.json"),
                ("Todos", "*.*")
            ],
            initialfile=nome_base  # Nome sugerido sem extensão
        )
        if novo_path:
            print(f"[DEBUG] Diálogo Salvar Como fechado. Caminho: {novo_path}")  # Debug
            enc = 'utf-8' if self.preferir_utf8.get() else self.encoding_usado
            try:
                conteudo_formatado = self.preparar_conteudo_para_formato(novo_path)
                with open(novo_path, 'w', encoding=enc) as file:
                    file.write(conteudo_formatado)
                print(f"[DEBUG] Salvo como: {novo_path} em {enc}\nPreview: {conteudo_formatado[:100]}...")
                messagebox.showinfo("Sucesso", f"Salvo como: {os.path.basename(novo_path)}\nEncoding: {enc}\nFormato aplicado!")
            except Exception as e:
                print(f"[DEBUG] Erro no salvamento: {str(e)}")  # Debug
                messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}\nVerifique o terminal para detalhes.")

# Rodar a aplicação
if __name__ == "__main__":
    root = tk.Tk()
    app = EditorReferencias(root)
    root.mainloop()

# pyinstaller --onefile --windowed --icon=icon_busca.ico "buscar_e_alterar.py"