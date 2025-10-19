# Images - Frontend Assets

## 📁 Pasta de Imagens (Frontend)

Esta pasta contém imagens estáticas acessíveis publicamente via URL no Next.js.

## 🎨 Logo da Empresa

**Coloque sua logo aqui:** `logo.png`

### Especificações

- **Formato**: PNG (preferível com fundo transparente)
- **Dimensões recomendadas**: 300-600 px de largura
- **Tamanho máximo**: 100 KB
- **Uso**: Aparece no header/navbar da aplicação web

### Acesso

Após adicionar a logo, ela estará disponível em:
- **URL**: `http://localhost:3000/images/logo.png`
- **Em componentes React**: `/images/logo.png`

### Exemplo de Uso (Next.js)

```tsx
import Image from 'next/image'

export default function Header() {
  return (
    <Image
      src="/images/logo.png"
      alt="Logo"
      width={200}
      height={60}
      priority
    />
  )
}
```

### Estrutura

```
public/
└── images/
    ├── logo.png        ← Sua logo
    ├── favicon.ico     ← (opcional) Ícone do navegador
    └── og-image.png    ← (opcional) Open Graph para redes sociais
```

## 📄 Documentação Completa

Para instruções detalhadas, veja: [../../docs/como-adicionar-logo.md](../../docs/como-adicionar-logo.md)
