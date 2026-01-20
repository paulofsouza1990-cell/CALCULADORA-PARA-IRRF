import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont

def calcular_inss_nota_fiscal(valor_bruto: float) -> float:
    """Calcula INSS para nota fiscal avulsa (11% fixo)"""
    inss_calculado = valor_bruto * 0.11
    # Se INSS calculado <= R$ 607,20, usar R$ 607,20
    # Se INSS calculado > R$ 607,20, usar o valor calculado
    if inss_calculado <= 607.20:
        return 607.20
    else:
        return inss_calculado

def calcular_irrf_2026(valor_bruto: float, inss: float, dependentes: int = 0) -> dict:
    """Calcula IRRF conforme tabela 2026"""
    DEDUCAO_DEPENDENTE = 189.59
    
    base_calculo = valor_bruto - inss - (dependentes * DEDUCAO_DEPENDENTE)
    
    if base_calculo <= 0:
        return {"irrf": 0.0, "base_calculo": 0.0, "aliquota": 0.0, "ir_base": 0.0, "reducao": 0.0}
    
    if base_calculo <= 5000:
        return {"irrf": 0.0, "base_calculo": base_calculo, "aliquota": 0.0, "ir_base": 0.0, "reducao": 0.0}
    
    ir_base = base_calculo * 0.275 - 908.73
    
    if 5000 < base_calculo <= 6500:
        reducao = 978.62 - (valor_bruto * 0.133145)
        irrf = max(0.0, ir_base - reducao)
    else:
        reducao = 0.0
        irrf = max(0.0, ir_base)
    
    return {
        "irrf": round(irrf, 2),
        "base_calculo": round(base_calculo, 2),
        "aliquota": 27.5,
        "ir_base": round(ir_base, 2),
        "reducao": round(reducao, 2)
    }

def calcular_desconto_simplificado(valor_bruto: float) -> float:
    """Desconto simplificado de 20% limitado a R$ 16.754,34"""
    return min(valor_bruto * 0.20, 16754.34)

class CalculadoraElegante:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora IRRF 2026 - Nota Fiscal Avulsa")
        self.root.geometry("700x800")
        self.root.configure(bg='#f0f0f0')
        
        # Configurar grid
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.criar_interface()
    
    def criar_interface(self):
        # Frame principal com scroll
        canvas = tk.Canvas(self.root, bg='#f0f0f0')
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = tk.Frame(scrollable_frame, bg='#2c3e50', height=100)
        header_frame.pack(fill='x', padx=20, pady=(20, 10))
        header_frame.pack_propagate(False)
        
        title_font = tkFont.Font(family="Arial", size=18, weight="bold")
        subtitle_font = tkFont.Font(family="Arial", size=10)
        
        tk.Label(header_frame, text="Calculadora IRRF 2026", 
                font=title_font, fg='white', bg='#2c3e50').pack(pady=(15, 5))
        tk.Label(header_frame, text="Nota Fiscal Avulsa • INSS 11% • Escolha Automática", 
                font=subtitle_font, fg='#ecf0f1', bg='#2c3e50').pack()
        
        # Frame de entrada
        input_frame = tk.LabelFrame(scrollable_frame, text=" Dados de Entrada ", 
                                   font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        input_frame.pack(fill='x', padx=20, pady=10)
        
        # Valor Bruto
        tk.Label(input_frame, text="Valor Bruto (R$):", font=("Arial", 11), 
                bg='#f0f0f0').grid(row=0, column=0, sticky='w', padx=15, pady=10)
        self.valor_var = tk.StringVar()
        entry_valor = tk.Entry(input_frame, textvariable=self.valor_var, font=("Arial", 11), 
                              width=20, relief='solid', bd=1)
        entry_valor.grid(row=0, column=1, padx=15, pady=10)
        entry_valor.bind('<KeyRelease>', self.calcular_automatico)
        
        # Dependentes
        tk.Label(input_frame, text="Dependentes:", font=("Arial", 11), 
                bg='#f0f0f0').grid(row=1, column=0, sticky='w', padx=15, pady=10)
        self.dependentes_var = tk.StringVar(value="0")
        entry_dep = tk.Entry(input_frame, textvariable=self.dependentes_var, font=("Arial", 11), 
                            width=20, relief='solid', bd=1)
        entry_dep.grid(row=1, column=1, padx=15, pady=10)
        entry_dep.bind('<KeyRelease>', self.calcular_automatico)
        
        # Botão calcular
        btn_frame = tk.Frame(scrollable_frame, bg='#f0f0f0')
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="CALCULAR", command=self.calcular, 
                 font=("Arial", 12, "bold"), bg='#3498db', fg='white', 
                 relief='flat', padx=30, pady=10, cursor='hand2').pack()
        
        # Frame de resultados
        self.resultado_frame = tk.LabelFrame(scrollable_frame, text=" Resultados ", 
                                           font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        self.resultado_frame.pack(fill='x', padx=20, pady=10)
        
        # Método escolhido
        self.metodo_frame = tk.Frame(self.resultado_frame, bg='#e8f5e8', relief='solid', bd=1)
        self.metodo_frame.pack(fill='x', padx=10, pady=10)
        
        self.metodo_label = tk.Label(self.metodo_frame, text="Método mais vantajoso será escolhido automaticamente", 
                                    font=("Arial", 10, "italic"), bg='#e8f5e8', fg='#27ae60')
        self.metodo_label.pack(pady=8)
        
        # Resultados principais
        self.criar_resultado_linha("Valor Bruto:", "R$ 0,00", "#3498db")
        self.criar_resultado_linha("INSS/Desconto:", "R$ 0,00", "#e74c3c")
        self.criar_resultado_linha("Base de Cálculo:", "R$ 0,00", "#f39c12")
        self.criar_resultado_linha("IRRF:", "R$ 0,00", "#e74c3c", True)
        self.criar_resultado_linha("Valor Líquido:", "R$ 0,00", "#27ae60", True)
        
        # Detalhamento do cálculo
        self.detalhe_frame = tk.LabelFrame(scrollable_frame, text=" Detalhamento do Cálculo ", 
                                         font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        self.detalhe_frame.pack(fill='x', padx=20, pady=10)
        
        self.detalhe_text = tk.Text(self.detalhe_frame, height=8, font=("Courier", 9), 
                                   bg='#f8f9fa', relief='solid', bd=1, state='disabled')
        self.detalhe_text.pack(fill='x', padx=10, pady=10)
        
        # Configurar canvas
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def criar_resultado_linha(self, label, valor, cor, destaque=False):
        frame = tk.Frame(self.resultado_frame, bg='#f0f0f0')
        frame.pack(fill='x', padx=10, pady=2)
        
        font_size = 12 if destaque else 11
        font_weight = "bold" if destaque else "normal"
        
        tk.Label(frame, text=label, font=("Arial", font_size, font_weight), 
                bg='#f0f0f0', fg='#2c3e50').pack(side='left')
        
        label_valor = tk.Label(frame, text=valor, font=("Arial", font_size, font_weight), 
                              bg='#f0f0f0', fg=cor)
        label_valor.pack(side='right')
        
        # Armazenar referência
        if not hasattr(self, 'labels_resultado'):
            self.labels_resultado = {}
        self.labels_resultado[label] = label_valor
    
    def calcular_automatico(self, event=None):
        """Calcula automaticamente quando o usuário digita"""
        try:
            valor_str = self.valor_var.get().replace(",", ".")
            if valor_str and float(valor_str) > 0:
                self.root.after(500, self.calcular)  # Delay de 500ms
        except:
            pass
    
    def calcular(self):
        try:
            valor_str = self.valor_var.get().replace(",", ".")
            valor_bruto = float(valor_str)
            dependentes = int(self.dependentes_var.get())
            
            if valor_bruto <= 0:
                raise ValueError("Valor deve ser maior que zero")
            
            # Calcular ambos os métodos
            inss_nota_fiscal = calcular_inss_nota_fiscal(valor_bruto)
            desconto_simplificado = calcular_desconto_simplificado(valor_bruto)
            
            resultado_inss = calcular_irrf_2026(valor_bruto, inss_nota_fiscal, dependentes)
            resultado_simplificado = calcular_irrf_2026(valor_bruto, desconto_simplificado, dependentes)
            
            # Escolher o mais vantajoso
            if resultado_simplificado["irrf"] < resultado_inss["irrf"]:
                resultado_final = resultado_simplificado
                desconto_usado = desconto_simplificado
                metodo_usado = "Desconto Simplificado (20%)"
                cor_metodo = "#9b59b6"
            else:
                resultado_final = resultado_inss
                desconto_usado = inss_nota_fiscal
                metodo_usado = "INSS (11%)"
                cor_metodo = "#e67e22"
            
            valor_liquido = valor_bruto - desconto_usado - resultado_final["irrf"]
            
            # Atualizar interface
            self.labels_resultado["Valor Bruto:"].config(text=f"R$ {valor_bruto:,.2f}")
            self.labels_resultado["INSS/Desconto:"].config(text=f"R$ {desconto_usado:,.2f}")
            self.labels_resultado["Base de Cálculo:"].config(text=f"R$ {resultado_final['base_calculo']:,.2f}")
            self.labels_resultado["IRRF:"].config(text=f"R$ {resultado_final['irrf']:,.2f}")
            self.labels_resultado["Valor Líquido:"].config(text=f"R$ {valor_liquido:,.2f}")
            
            # Atualizar método escolhido
            self.metodo_frame.config(bg='#fff3cd' if metodo_usado.startswith("INSS") else '#e8f5e8')
            self.metodo_label.config(
                text=f"Metodo: {metodo_usado} (Mais Vantajoso)",
                bg='#fff3cd' if metodo_usado.startswith("INSS") else '#e8f5e8',
                fg=cor_metodo
            )
            
            # Detalhamento
            self.atualizar_detalhamento(valor_bruto, desconto_usado, resultado_final, metodo_usado)
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Entrada inválida: {e}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro no cálculo: {e}")o - desconto_usado - resultado_final["irrf"]
            
            # Atualizar interface
            self.labels_resultado["Valor Bruto:"].config(text=f"R$ {valor_bruto:,.2f}")
            self.labels_resultado["INSS/Desconto:"].config(text=f"R$ {desconto_usado:,.2f}")
            self.labels_resultado["Base de Cálculo:"].config(text=f"R$ {resultado_final['base_calculo']:,.2f}")
            self.labels_resultado["IRRF:"].config(text=f"R$ {resultado_final['irrf']:,.2f}")
            self.labels_resultado["Valor Líquido:"].config(text=f"R$ {valor_liquido:,.2f}")
            
            # Atualizar método escolhido
            self.metodo_frame.config(bg='#fff3cd' if metodo_usado.startswith("INSS") else '#e8f5e8')
            self.metodo_label.config(
                text=f"✓ {metodo_usado} (Mais Vantajoso)",
                bg='#fff3cd' if metodo_usado.startswith("INSS") else '#e8f5e8',
                fg=cor_metodo
            )
            
            # Detalhamento
            self.atualizar_detalhamento(valor_bruto, desconto_usado, resultado_final, metodo_usado)
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Entrada inválida: {e}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro no cálculo: {e}")
    
    def atualizar_detalhamento(self, valor_bruto, desconto, resultado, metodo):
        self.detalhe_text.config(state='normal')
        self.detalhe_text.delete(1.0, tk.END)
        
        texto = f"""CÁLCULO DETALHADO - {metodo}
{'='*50}
1. Valor Bruto: R$ {valor_bruto:,.2f}
2. Desconto ({metodo}): R$ {desconto:,.2f}
3. Base de Cálculo: R$ {resultado['base_calculo']:,.2f}

CÁLCULO DO IRRF:
4. IR Base: {resultado['base_calculo']:,.2f} × 27,5% - 908,73 = R$ {resultado['ir_base']:,.2f}"""
        
        if resultado['reducao'] > 0:
            texto += f"""
5. Redução (Faixa Transição): R$ {resultado['reducao']:,.2f}
6. IRRF Final: {resultado['ir_base']:,.2f} - {resultado['reducao']:,.2f} = R$ {resultado['irrf']:,.2f}"""
        else:
            texto += f"""
5. IRRF Final: R$ {resultado['irrf']:,.2f}"""
        
        self.detalhe_text.insert(1.0, texto)
        self.detalhe_text.config(state='disabled')

if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraElegante(root)
    root.mainloop()
    
    def atualizar_detalhamento(self, valor_bruto, desconto, resultado, metodo):
        self.detalhe_text.config(state='normal')
        self.detalhe_text.delete(1.0, tk.END)
        
        # Mostrar cálculo do INSS
        inss_calculado = valor_bruto * 0.11
        inss_usado = 607.20 if inss_calculado <= 607.20 else inss_calculado
        
        texto = f"""CALCULO DETALHADO - {metodo}
{'='*50}
1. Valor Bruto: R$ {valor_bruto:,.2f}

CALCULO DO INSS (11%):
2. INSS Calculado: {valor_bruto:,.2f} x 11% = R$ {inss_calculado:,.2f}
3. INSS Usado: R$ {inss_usado:,.2f} (minimo R$ 607,20)

DESCONTO SIMPLIFICADO (20%):
4. Desconto 20%: {valor_bruto:,.2f} x 20% = R$ {min(valor_bruto * 0.20, 16754.34):,.2f}

METODO ESCOLHIDO: {metodo}
5. Desconto Aplicado: R$ {desconto:,.2f}
6. Base de Calculo: R$ {resultado['base_calculo']:,.2f}

CALCULO DO IRRF:
7. IR Base: {resultado['base_calculo']:,.2f} x 27,5% - 908,73 = R$ {resultado['ir_base']:,.2f}"""
        
        if resultado['reducao'] > 0:
            texto += f"""
8. Reducao (Faixa Transicao): R$ {resultado['reducao']:,.2f}
9. IRRF Final: {resultado['ir_base']:,.2f} - {resultado['reducao']:,.2f} = R$ {resultado['irrf']:,.2f}"""
        else:
            texto += f"""
8. IRRF Final: R$ {resultado['irrf']:,.2f}"""
        
        self.detalhe_text.insert(1.0, texto)
        self.detalhe_text.config(state='disabled')

if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraElegante(root)
    root.mainloop()