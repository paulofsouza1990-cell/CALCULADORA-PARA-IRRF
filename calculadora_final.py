import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkFont

def calcular_inss_nota_fiscal(valor_bruto: float) -> float:
    """Calcula INSS para nota fiscal avulsa (11% fixo)"""
    inss_calculado = valor_bruto * 0.11
    # Se INSS calculado <= R$ 607,20, usar R$ 607,20
    # Se INSS calculado > R$ 607,20, usar o valor calculado limitado a R$ 932,31
    if inss_calculado <= 607.20:
        return 607.20
    else:
        return min(inss_calculado, 932.31)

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

class CalculadoraIRRF:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora IRRF 2026 - Nota Fiscal Avulsa")
        self.root.geometry("800x900")
        self.root.configure(bg='#f0f0f0')
        
        self.criar_interface()
    
    def criar_interface(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header_frame = tk.Frame(main_frame, bg='#2c3e50', height=80)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="Calculadora IRRF 2026", 
                font=("Arial", 18, "bold"), fg='white', bg='#2c3e50').pack(pady=(15, 5))
        tk.Label(header_frame, text="Nota Fiscal Avulsa • INSS 11% (Autônomo)", 
                font=("Arial", 10), fg='#ecf0f1', bg='#2c3e50').pack()
        
        # Frame de entrada
        input_frame = tk.LabelFrame(main_frame, text=" Dados de Entrada ", 
                                   font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        input_frame.pack(fill='x', pady=10)
        
        # Valor Bruto
        tk.Label(input_frame, text="Valor Bruto (R$):", font=("Arial", 11), 
                bg='#f0f0f0').grid(row=0, column=0, sticky='w', padx=15, pady=10)
        self.valor_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.valor_var, font=("Arial", 11), 
                width=20).grid(row=0, column=1, padx=15, pady=10)
        
        # Dependentes
        tk.Label(input_frame, text="Dependentes:", font=("Arial", 11), 
                bg='#f0f0f0').grid(row=1, column=0, sticky='w', padx=15, pady=10)
        self.dependentes_var = tk.StringVar(value="0")
        tk.Entry(input_frame, textvariable=self.dependentes_var, font=("Arial", 11), 
                width=20).grid(row=1, column=1, padx=15, pady=10)
        
        # Botão calcular
        tk.Button(main_frame, text="CALCULAR", command=self.calcular, 
                 font=("Arial", 12, "bold"), bg='#3498db', fg='white', 
                 padx=30, pady=10).pack(pady=15)
        
        # Frame de resultados
        resultado_frame = tk.LabelFrame(main_frame, text=" Resultados ", 
                                       font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        resultado_frame.pack(fill='x', pady=10)
        
        # Método escolhido
        self.metodo_frame = tk.Frame(resultado_frame, bg='#e8f5e8', relief='solid', bd=1)
        self.metodo_frame.pack(fill='x', padx=10, pady=10)
        
        self.metodo_label = tk.Label(self.metodo_frame, text="Método: INSS 11% (Autônomo)", 
                                    font=("Arial", 10, "bold"), bg='#fff3cd', fg='#e67e22')
        self.metodo_label.pack(pady=8)
        
        # Resultados
        self.labels_resultado = {}
        campos = [
            ("Valor Bruto:", "#3498db"),
            ("INSS:", "#e74c3c"),
            ("Base de Cálculo:", "#f39c12"),
            ("IRRF:", "#e74c3c"),
            ("Valor Líquido:", "#27ae60")
        ]
        
        for campo, cor in campos:
            frame = tk.Frame(resultado_frame, bg='#f0f0f0')
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame, text=campo, font=("Arial", 11, "bold"), 
                    bg='#f0f0f0', fg='#2c3e50').pack(side='left')
            
            label_valor = tk.Label(frame, text="R$ 0,00", font=("Arial", 11, "bold"), 
                                  bg='#f0f0f0', fg=cor)
            label_valor.pack(side='right')
            self.labels_resultado[campo] = label_valor
        
        # Detalhamento
        detalhe_frame = tk.LabelFrame(main_frame, text=" Detalhamento do Cálculo ", 
                                     font=("Arial", 12, "bold"), fg='#2c3e50', bg='#f0f0f0')
        detalhe_frame.pack(fill='both', expand=True, pady=10)
        
        # Scrollbar para o texto
        text_frame = tk.Frame(detalhe_frame)
        text_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.detalhe_text = tk.Text(text_frame, height=12, font=("Courier", 10), 
                                   bg='#f8f9fa', wrap='word')
        scrollbar = tk.Scrollbar(text_frame, orient='vertical', command=self.detalhe_text.yview)
        self.detalhe_text.configure(yscrollcommand=scrollbar.set)
        
        self.detalhe_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def calcular(self):
        try:
            valor_str = self.valor_var.get().replace(",", ".")
            valor_bruto = float(valor_str)
            dependentes = int(self.dependentes_var.get())
            
            if valor_bruto <= 0:
                raise ValueError("Valor deve ser maior que zero")
            
            # Calcular apenas INSS (remover desconto 20%)
            inss_nota_fiscal = calcular_inss_nota_fiscal(valor_bruto)
            resultado_final = calcular_irrf_2026(valor_bruto, inss_nota_fiscal, dependentes)
            
            valor_liquido = valor_bruto - inss_nota_fiscal - resultado_final["irrf"]
            
            # Atualizar interface
            self.labels_resultado["Valor Bruto:"].config(text=f"R$ {valor_bruto:,.2f}")
            self.labels_resultado["INSS:"].config(text=f"R$ {inss_nota_fiscal:,.2f}")
            self.labels_resultado["Base de Cálculo:"].config(text=f"R$ {resultado_final['base_calculo']:,.2f}")
            self.labels_resultado["IRRF:"].config(text=f"R$ {resultado_final['irrf']:,.2f}")
            self.labels_resultado["Valor Líquido:"].config(text=f"R$ {valor_liquido:,.2f}")
            
            # Atualizar método
            self.metodo_frame.config(bg='#fff3cd')
            self.metodo_label.config(text="Método: INSS 11% (Autônomo)", bg='#fff3cd')
            
            # Detalhamento
            self.atualizar_detalhamento(valor_bruto, inss_nota_fiscal, resultado_final)
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Entrada inválida: {e}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro no cálculo: {e}")
    
    def atualizar_detalhamento(self, valor_bruto, inss_usado, resultado_final):
        self.detalhe_text.delete(1.0, tk.END)
        
        # Cálculo do INSS
        inss_calculado = valor_bruto * 0.11
        
        texto = f"""CALCULADORA IRRF 2026 - NOTA FISCAL AVULSA (AUTÔNOMO)
{'='*60}

1. VALOR BRUTO: R$ {valor_bruto:,.2f}

2. CÁLCULO DO INSS (11%):
   - INSS Calculado: {valor_bruto:,.2f} x 11% = R$ {inss_calculado:,.2f}
   - INSS Usado: R$ {inss_usado:,.2f}
   - Regra: Mínimo R$ 607,20 | Máximo R$ 932,31

3. CÁLCULO DO IRRF:
   - Base de Cálculo: R$ {resultado_final['base_calculo']:,.2f}
   - IR Base: {resultado_final['base_calculo']:,.2f} x 27,5% - 908,73 = R$ {resultado_final['ir_base']:,.2f}"""
        
        if resultado_final['reducao'] > 0:
            texto += f"""
   - Redução (Faixa Transição): R$ {resultado_final['reducao']:,.2f}
   - IRRF Final: {resultado_final['ir_base']:,.2f} - {resultado_final['reducao']:,.2f} = R$ {resultado_final['irrf']:,.2f}"""
        else:
            texto += f"""
   - IRRF Final: R$ {resultado_final['irrf']:,.2f}"""
        
        valor_liquido = valor_bruto - inss_usado - resultado_final['irrf']
        texto += f"""

4. RESULTADO FINAL:
   - Valor Bruto: R$ {valor_bruto:,.2f}
   - (-) INSS: R$ {inss_usado:,.2f}
   - (-) IRRF: R$ {resultado_final['irrf']:,.2f}
   - (=) VALOR LÍQUIDO: R$ {valor_liquido:,.2f}"""
        
        self.detalhe_text.insert(1.0, texto)

if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraIRRF(root)
    root.mainloop()