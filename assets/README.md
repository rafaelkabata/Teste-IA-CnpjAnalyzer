# Assets - Logo e Recursos

## 📁 Pasta de Assets

Esta pasta contém recursos estáticos usados pelo backend, especialmente para geração de PDFs.

## 🎨 Logo da Empresa

**Coloque sua logo aqui:** `logo.png`

### Especificações

- **Formato**: PNG (com fundo transparente) ou JPG
- **Dimensões recomendadas**: 450 x 150 pixels (ratio 3:1)
- **Tamanho máximo**: 500 KB
- **Uso**: Aparece no cabeçalho dos PDFs gerados

### Exemplo

```
assets/
└── logo.png  ← COLOQUE SUA LOGO AQUI
```

### Como Adicionar

1. Copie sua logo para esta pasta:
   ```bash
   cp /caminho/para/sua/logo.png assets/logo.png
   ```

2. Reinicie o servidor (se estiver rodando)

3. Teste gerando um PDF - a logo aparecerá no topo do documento

## 📄 Documentação Completa

Para instruções detalhadas, veja: [docs/como-adicionar-logo.md](../docs/como-adicionar-logo.md)

---

**Nota**: Se o arquivo `logo.png` não existir, o PDF será gerado normalmente sem a logo (não causará erro).
