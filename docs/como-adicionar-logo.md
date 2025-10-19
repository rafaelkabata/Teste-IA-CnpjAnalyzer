# Como Adicionar a Logo no Sistema

Este guia explica onde colocar sua `logo.png` para que ela apareça tanto no **frontend (página web)** quanto no **PDF gerado**.

---

## 📁 Onde Colocar a Logo

### 1. Logo para o **PDF** (Backend)

**Local**: `assets/logo.png`

```
bmad_teste/
├── assets/               ← CRIE ESTA PASTA (se não existir)
│   └── logo.png         ← COLOQUE SUA LOGO AQUI
├── app/
├── docs/
└── ...
```

**Passos:**

1. Crie a pasta `assets` na raiz do projeto (se não existir):
   ```bash
   mkdir assets
   ```

2. Copie sua logo para lá:
   ```bash
   # Windows
   copy C:\caminho\para\sua\logo.png assets\logo.png

   # Linux/Mac
   cp /caminho/para/sua/logo.png assets/logo.png
   ```

3. Pronto! O PDF generator já está configurado para usar `assets/logo.png`

---

### 2. Logo para o **Frontend** (Página Web)

**Local**: `cnpj-analyzer-frontend/public/images/logo.png`

```
bmad_teste/
└── cnpj-analyzer-frontend/
    ├── public/
    │   └── images/        ← CRIE ESTA PASTA (se não existir)
    │       └── logo.png   ← COLOQUE SUA LOGO AQUI
    ├── src/
    └── ...
```

**Passos:**

1. Crie a pasta `images` dentro de `public` (se não existir):
   ```bash
   mkdir cnpj-analyzer-frontend/public/images
   ```

2. Copie sua logo para lá:
   ```bash
   # Windows
   copy C:\caminho\para\sua\logo.png cnpj-analyzer-frontend\public\images\logo.png

   # Linux/Mac
   cp /caminho/para/sua/logo.png cnpj-analyzer-frontend/public/images/logo.png
   ```

3. A logo estará acessível via URL: `http://localhost:3000/images/logo.png`

---

## 🎨 Especificações Recomendadas da Logo

### Formato
- **Formato preferido**: PNG com fundo transparente
- **Formato aceito**: PNG, JPG, SVG (para PDF: PNG ou JPG funcionam melhor)

### Dimensões
- **Largura ideal**: 300-600px
- **Altura ideal**: 100-200px
- **Aspect Ratio**: ~3:1 (largura 3x maior que altura)

### Tamanho do Arquivo
- **Recomendado**: < 100 KB
- **Máximo**: < 500 KB

### Exemplo de Logo Ideal
```
┌─────────────────────────┐
│                         │
│    SUA EMPRESA          │  ← 150px altura
│                         │
└─────────────────────────┘
         450px largura
```

---

## 💻 Como Usar no Frontend (Next.js)

### Opção 1: Usar no componente (Recomendado)

Crie ou edite um componente React:

```tsx
// src/components/Header.tsx
import Image from 'next/image'

export default function Header() {
  return (
    <header className="bg-white shadow">
      <div className="container mx-auto px-4 py-4">
        <Image
          src="/images/logo.png"
          alt="Logo da Empresa"
          width={200}
          height={60}
          priority
        />
      </div>
    </header>
  )
}
```

### Opção 2: Usar como imagem HTML simples

```jsx
<img
  src="/images/logo.png"
  alt="Logo da Empresa"
  className="h-16 w-auto"
/>
```

### Opção 3: Usar no layout principal

```tsx
// src/app/layout.tsx
import Image from 'next/image'

export default function RootLayout({ children }) {
  return (
    <html lang="pt-BR">
      <body>
        <nav className="bg-white border-b">
          <Image
            src="/images/logo.png"
            alt="Logo"
            width={180}
            height={50}
          />
        </nav>
        {children}
      </body>
    </html>
  )
}
```

---

## 📄 Como a Logo Aparece no PDF

O PDF generator já está configurado para:

1. **Procurar a logo** em `assets/logo.png`
2. **Carregar automaticamente** se o arquivo existir
3. **Redimensionar proporcionalmente** para 6cm de largura
4. **Centralizar** no topo do documento
5. **Adicionar espaçamento** de 0.5cm abaixo da logo

### Exemplo do PDF Gerado

```
┌─────────────────────────────────────┐
│                                     │
│         [LOGO CENTRALIZADA]         │  ← Sua logo aparece aqui
│                                     │
│   Relatório de Análise de CNPJ     │
│                                     │
│   Dados da Empresa                  │
│   ┌──────────────────────────────┐ │
│   │ CNPJ: 12.345.678/0001-95    │ │
│   │ Razão Social: ...            │ │
│   └──────────────────────────────┘ │
│                                     │
│   ...                               │
└─────────────────────────────────────┘
```

---

## 🔧 Configuração Avançada

### Alterar o Caminho da Logo (Backend)

Se quiser usar outro caminho, edite o arquivo [app/config.py](../app/config.py):

```python
class Settings(BaseSettings):
    # PDF Generation
    PRINCIPIA_LOGO_PATH: str = "assets/logo.png"  # ← Altere aqui
```

Ou defina via variável de ambiente no `.env`:

```bash
PRINCIPIA_LOGO_PATH=caminho/customizado/para/logo.png
```

### Personalizar Tamanho da Logo no PDF

Edite [app/reports/pdf_generator.py](../app/reports/pdf_generator.py):

```python
# Linha ~98
logo = Image(logo_path, width=6 * cm, height=2 * cm, kind='proportional')
#                              ↑ Altere aqui (largura máxima)
#                                           ↑ Altere aqui (altura máxima)
```

---

## ✅ Checklist de Instalação

Use este checklist para garantir que tudo está correto:

### Backend (PDF)
- [ ] Pasta `assets/` existe na raiz do projeto
- [ ] Arquivo `assets/logo.png` existe e tem menos de 500 KB
- [ ] Logo tem dimensões razoáveis (recomendado: 450x150px)
- [ ] Formato é PNG ou JPG

### Frontend (Web)
- [ ] Pasta `cnpj-analyzer-frontend/public/images/` existe
- [ ] Arquivo `cnpj-analyzer-frontend/public/images/logo.png` existe
- [ ] Logo tem fundo transparente (PNG) ou fundo branco
- [ ] Logo foi importada no componente React desejado

### Testes
- [ ] Iniciar backend: `python -m uvicorn app.main:app --reload`
- [ ] Iniciar frontend: `cd cnpj-analyzer-frontend && npm run dev`
- [ ] Verificar logo no navegador: `http://localhost:3000`
- [ ] Gerar um PDF de teste e verificar se a logo aparece

---

## 🐛 Solução de Problemas

### Problema: Logo não aparece no PDF

**Verificar:**
1. Caminho correto: `assets/logo.png` (relativo à raiz do projeto)
2. Permissões de leitura do arquivo
3. Formato do arquivo (PNG ou JPG)
4. Logs do servidor: procure por `logo_not_found` ou `logo_load_failed`

**Solução:**
```bash
# Verificar se o arquivo existe
ls -la assets/logo.png

# Verificar permissões (Linux/Mac)
chmod 644 assets/logo.png

# Testar importação manualmente
python -c "from PIL import Image; img = Image.open('assets/logo.png'); print(f'Tamanho: {img.size}')"
```

---

### Problema: Logo não aparece no Frontend

**Verificar:**
1. Caminho correto: `public/images/logo.png` (dentro do projeto Next.js)
2. Servidor frontend está rodando
3. Build foi refeito após adicionar a logo

**Solução:**
```bash
# Verificar arquivo
ls -la cnpj-analyzer-frontend/public/images/logo.png

# Testar URL diretamente
# Abra no navegador: http://localhost:3000/images/logo.png

# Se não aparecer, reinicie o servidor Next.js
cd cnpj-analyzer-frontend
npm run dev
```

---

### Problema: Logo muito grande ou pequena no PDF

**Ajustar tamanho:**

Edite [app/reports/pdf_generator.py](../app/reports/pdf_generator.py), linha ~98:

```python
# Logo pequena
logo = Image(logo_path, width=4 * cm, height=1.5 * cm, kind='proportional')

# Logo média (padrão)
logo = Image(logo_path, width=6 * cm, height=2 * cm, kind='proportional')

# Logo grande
logo = Image(logo_path, width=8 * cm, height=3 * cm, kind='proportional')
```

---

### Problema: Logo distorcida

**Causa:** Proporções incorretas da imagem original

**Solução:**
1. Use `kind='proportional'` (já configurado por padrão)
2. Ou ajuste a logo original para ter aspect ratio 3:1 (largura 3x a altura)

---

## 📝 Exemplo Completo de Uso

### 1. Preparar a Logo

```bash
# Criar pastas
mkdir -p assets
mkdir -p cnpj-analyzer-frontend/public/images

# Copiar logo
cp minha-logo.png assets/logo.png
cp minha-logo.png cnpj-analyzer-frontend/public/images/logo.png
```

### 2. Verificar Configuração

```bash
# Verificar backend
cat app/config.py | grep LOGO
# Saída esperada: PRINCIPIA_LOGO_PATH: str = "assets/logo.png"

# Testar se arquivo existe
ls -la assets/logo.png
```

### 3. Testar no Frontend

Crie `cnpj-analyzer-frontend/src/components/Logo.tsx`:

```tsx
import Image from 'next/image'

export default function Logo() {
  return (
    <div className="flex justify-center p-4">
      <Image
        src="/images/logo.png"
        alt="Logo da Empresa"
        width={200}
        height={60}
        priority
      />
    </div>
  )
}
```

Use no seu layout:

```tsx
import Logo from '@/components/Logo'

export default function Page() {
  return (
    <div>
      <Logo />
      {/* Resto da página */}
    </div>
  )
}
```

### 4. Testar Geração de PDF

```bash
# Iniciar servidor
python -m uvicorn app.main:app --reload

# Em outro terminal, fazer análise de teste
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "11.222.333/0001-81"}'

# Verificar se PDF foi gerado com a logo
```

---

## 📚 Referências

- **ReportLab Docs**: [reportlab.com/docs](https://www.reportlab.com/docs/)
- **Next.js Image**: [nextjs.org/docs/api-reference/next/image](https://nextjs.org/docs/api-reference/next/image)
- **PNG Optimization**: [tinypng.com](https://tinypng.com/)

---

## 🎯 Resumo Rápido

| Item | Localização | Arquivo |
|------|-------------|---------|
| **Logo para PDF** | `assets/` | `logo.png` |
| **Logo para Web** | `cnpj-analyzer-frontend/public/images/` | `logo.png` |
| **Config Backend** | `app/config.py` | `PRINCIPIA_LOGO_PATH` |
| **PDF Generator** | `app/reports/pdf_generator.py` | Linha 94-105 |

**Comando Rápido:**
```bash
# Copiar logo para ambos os locais
cp minha-logo.png assets/logo.png
cp minha-logo.png cnpj-analyzer-frontend/public/images/logo.png
```

Pronto! Sua logo aparecerá em ambos os lugares! 🎉
