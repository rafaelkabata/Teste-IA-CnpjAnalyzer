import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "CNPJ Analyzer - Principia",
  description: "Análise automatizada de CNPJs para instituições de ensino",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR">
      <body style={{ margin: 0, padding: 0, fontFamily: "Arial, sans-serif" }}>
        {children}
      </body>
    </html>
  );
}
