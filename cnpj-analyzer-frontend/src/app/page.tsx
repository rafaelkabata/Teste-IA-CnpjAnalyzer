"use client";

import { useState } from "react";
import {
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis
} from 'recharts';

interface AnalysisResult {
  analysis_id: string;
  cnpj: string;
  company_data: {
    razao_social: string;
    situacao_cadastral: string;
    capital_social: string;
    municipio: string;
    uf: string;
  };
  total_score: number;
  classification: {
    level: string;
    description: string;
  };
  decision: {
    approved: boolean;
    justification: string;
    recommendations: string[];
  };
  risk_metrics: Record<string, any>;
}

// Helper function to transform metrics data for Radar Chart
const transformToRadarData = (metrics: Record<string, any>) => {
  const metricNames: Record<string, string> = {
    'metric_1_cadastral_status': 'Cadastral',
    'metric_2_registration_time': 'Maturidade',
    'metric_3_share_capital': 'Capital',
    'metric_4_legal_nature': 'Natureza',
    'metric_5_cnae_match': 'CNAE',
    'metric_6_emec_credentials': 'e-MEC',
    'metric_7_contact_quality': 'Contato',
    'metric_8_special_situation': 'Situação'
  };

  return Object.entries(metrics).map(([key, value]: [string, any]) => ({
    metric: metricNames[key] || key,
    // Calcula percentual de aproveitamento: (weighted_score / weight) * 100
    // weighted_score já vem limitado ao peso máximo
    value: value.weight > 0 ? Math.round((value.weighted_score / value.weight) * 100) : 0,
    fullMark: 100
  }));
};

export default function Home() {
  const [cnpj, setCnpj] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState("");
  const [loadingStep, setLoadingStep] = useState("");

  // Cache para evitar requisições duplicadas (válido por 5 minutos)
  const [analysisCache, setAnalysisCache] = useState<Record<string, { result: AnalysisResult; timestamp: number }>>({});

  // Valida CNPJ com dígito verificador
  const validateCNPJ = (cnpj: string): boolean => {
    const cleanCNPJ = cnpj.replace(/\D/g, "");

    if (cleanCNPJ.length !== 14) return false;

    // Rejeita CNPJs com todos os dígitos iguais
    if (/^(\d)\1+$/.test(cleanCNPJ)) return false;

    // Validação dos dígitos verificadores
    let size = cleanCNPJ.length - 2;
    let numbers = cleanCNPJ.substring(0, size);
    const digits = cleanCNPJ.substring(size);
    let sum = 0;
    let pos = size - 7;

    for (let i = size; i >= 1; i--) {
      sum += parseInt(numbers.charAt(size - i)) * pos--;
      if (pos < 2) pos = 9;
    }

    let result = sum % 11 < 2 ? 0 : 11 - (sum % 11);
    if (result !== parseInt(digits.charAt(0))) return false;

    size = size + 1;
    numbers = cleanCNPJ.substring(0, size);
    sum = 0;
    pos = size - 7;

    for (let i = size; i >= 1; i--) {
      sum += parseInt(numbers.charAt(size - i)) * pos--;
      if (pos < 2) pos = 9;
    }

    result = sum % 11 < 2 ? 0 : 11 - (sum % 11);
    if (result !== parseInt(digits.charAt(1))) return false;

    return true;
  };

  const formatCNPJ = (value: string) => {
    const numbers = value.replace(/\D/g, "");
    if (numbers.length <= 14) {
      return numbers
        .replace(/(\d{2})(\d)/, "$1.$2")
        .replace(/(\d{3})(\d)/, "$1.$2")
        .replace(/(\d{3})(\d)/, "$1/$2")
        .replace(/(\d{4})(\d)/, "$1-$2");
    }
    return value;
  };

  const handleCNPJChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const formatted = formatCNPJ(e.target.value);
    setCnpj(formatted);
    // Limpa erro quando usuário começa a digitar
    if (error) setError("");
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setResult(null);

    const cleanCNPJ = cnpj.replace(/\D/g, "");

    // Validação frontend antes de enviar
    if (!validateCNPJ(cleanCNPJ)) {
      setError("CNPJ inválido. Verifique os dígitos e tente novamente.");
      return;
    }

    // Verificar cache (válido por 5 minutos)
    const CACHE_DURATION = 5 * 60 * 1000; // 5 minutos
    const cachedData = analysisCache[cleanCNPJ];
    if (cachedData && Date.now() - cachedData.timestamp < CACHE_DURATION) {
      setResult(cachedData.result);
      setError(""); // Clear any previous errors
      return;
    }

    setLoading(true);
    setLoadingStep("Iniciando análise...");

    // Timeout de 30 segundos
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 30000);

    try {
      // Etapa 1: Iniciar análise
      setLoadingStep("Consultando dados do CNPJ...");
      const analyzeResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/analyze`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ cnpj: cleanCNPJ }),
          signal: controller.signal,
        }
      );

      clearTimeout(timeoutId);

      if (!analyzeResponse.ok) {
        // Tentar extrair mensagem de erro específica da API
        let errorMessage = "Erro ao processar a requisição";

        try {
          const errorData = await analyzeResponse.json();

          if (errorData?.error?.message) {
            errorMessage = errorData.error.message;
          } else if (errorData?.detail?.error?.message) {
            errorMessage = errorData.detail.error.message;
          }

          // Tratamento específico por status code
          switch (analyzeResponse.status) {
            case 404:
              errorMessage = errorData?.error?.message || errorData?.detail?.error?.message || "CNPJ não encontrado";
              break;
            case 429:
              const retryAfter = errorData?.error?.details?.retry_after_seconds || errorData?.detail?.error?.details?.retry_after_seconds;
              if (retryAfter) {
                errorMessage = `Limite de requisições excedido. Aguarde ${retryAfter} segundos antes de tentar novamente.`;
              } else {
                errorMessage = errorData?.error?.message || errorData?.detail?.error?.message || "Limite de requisições excedido. Aguarde alguns instantes.";
              }
              break;
            case 502:
            case 503:
              errorMessage = "Serviço temporariamente indisponível. Tente novamente em alguns instantes.";
              break;
            case 504:
              errorMessage = "Tempo de resposta excedido. Por favor, tente novamente.";
              break;
          }
        } catch {
          // Se não conseguir parsear o JSON, usar mensagem genérica baseada no status
          if (analyzeResponse.status === 404) {
            errorMessage = "CNPJ não encontrado";
          } else if (analyzeResponse.status === 429) {
            errorMessage = "Limite de requisições excedido. Aguarde alguns instantes.";
          }
        }

        throw new Error(errorMessage);
      }

      const analyzeData = await analyzeResponse.json();
      const analysisId = analyzeData.analysis_id;

      // Etapa 2: Buscar resultado
      setLoadingStep("Processando análise de risco...");
      const resultResponse = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/api/analyses/${analysisId}`,
        { signal: controller.signal }
      );

      if (!resultResponse.ok) {
        let errorMessage = "Erro ao buscar resultado";

        try {
          const errorData = await resultResponse.json();
          if (errorData?.error?.message) {
            errorMessage = errorData.error.message;
          } else if (errorData?.detail?.error?.message) {
            errorMessage = errorData.detail.error.message;
          }
        } catch {
          // Usar mensagem genérica se não conseguir parsear
        }

        throw new Error(errorMessage);
      }

      setLoadingStep("Finalizando...");
      const resultData = await resultResponse.json();

      // Salvar no cache
      setAnalysisCache(prevCache => ({
        ...prevCache,
        [cleanCNPJ]: {
          result: resultData,
          timestamp: Date.now()
        }
      }));

      setResult(resultData);
    } catch (err) {
      // Tratamento de timeout
      if (err instanceof Error && err.name === 'AbortError') {
        setError("Tempo de resposta excedido (30s). Por favor, tente novamente.");
      }
      // Tratamento de erros de rede
      else if (err instanceof TypeError && err.message.includes('fetch')) {
        setError("Erro de conexão. Verifique sua internet e tente novamente.");
      } else {
        setError(
          err instanceof Error ? err.message : "Erro desconhecido"
        );
      }
    } finally {
      clearTimeout(timeoutId);
      setLoading(false);
      setLoadingStep("");
    }
  };

  const downloadPDF = async () => {
    if (!result) return;

    // Importar html2pdf dinamicamente apenas no cliente
    const html2pdf = (await import('html2pdf.js')).default;

    // Carregar logo e converter para Base64
    let logoBase64 = '';
    try {
      const response = await fetch('/logo.png');
      const blob = await response.blob();
      logoBase64 = await new Promise<string>((resolve) => {
        const reader = new FileReader();
        reader.onloadend = () => resolve(reader.result as string);
        reader.readAsDataURL(blob);
      });
    } catch (error) {
      console.error('Erro ao carregar logo:', error);
    }

    // Criar elemento temporário com o conteúdo HTML
    const element = document.createElement('div');
    element.innerHTML = `
      <div style="font-family: Arial, sans-serif; padding: 40px;">
        ${logoBase64 ? `<div style="text-align: center; margin-bottom: 30px;">
          <img src="${logoBase64}" alt="Principia Logo" style="height: 80px; max-width: 100%;">
        </div>` : ''}

        <h1 style="color: #000; border-bottom: 2px solid #000; padding-bottom: 10px;">
          Relatório de Análise de CNPJ
        </h1>

        <h2 style="color: #333; margin-top: 30px;">Dados da Empresa</h2>
        <div style="margin: 10px 0;"><strong>CNPJ:</strong> ${result.cnpj}</div>
        <div style="margin: 10px 0;"><strong>Razão Social:</strong> ${result.company_data.razao_social}</div>
        <div style="margin: 10px 0;"><strong>Situação:</strong> ${result.company_data.situacao_cadastral}</div>
        <div style="margin: 10px 0;"><strong>Capital Social:</strong> R$ ${result.company_data.capital_social}</div>
        <div style="margin: 10px 0;"><strong>Localização:</strong> ${result.company_data.municipio}/${result.company_data.uf}</div>

        <h2 style="color: #333; margin-top: 30px;">Classificação</h2>
        <div style="margin: 10px 0;"><strong>Nível:</strong> <span style="color: ${result.decision.approved ? 'green' : 'red'}; font-weight: bold;">${result.classification.level}</span></div>
        <div style="margin: 10px 0;"><strong>Score Total:</strong> ${Math.min(result.total_score, 100)} pontos</div>
        <div style="margin: 10px 0;">${result.classification.description}</div>

        <h2 style="color: #333; margin-top: 30px;">Justificativa</h2>
        <p style="line-height: 1.6;">${result.decision.justification}</p>

        <h2 style="color: #333; margin-top: 30px;">Recomendações</h2>
        <ul style="line-height: 1.8;">
          ${result.decision.recommendations.map(rec => `<li>${rec}</li>`).join('')}
        </ul>

        <h2 style="color: #333; margin-top: 30px;">Métricas Detalhadas</h2>
        ${Object.entries(result.risk_metrics).map(([key, value]: [string, any]) => `
          <div style="margin: 15px 0; padding: 10px; border-left: 3px solid #666; background-color: #f5f5f5;">
            <strong>${key.replace(/_/g, ' ').toUpperCase()}</strong><br>
            Score: ${value.score} | Peso: ${value.weight} | Score Ponderado: ${value.weighted_score}<br>
            <span style="color: #555; font-size: 14px;">${value.justification}</span>
          </div>
        `).join('')}

        <p style="margin-top: 40px; color: #666; font-size: 12px;">
          Relatório gerado em ${new Date().toLocaleString('pt-BR')}<br>
          Sistema CNPJ Analyzer - Principia Educação
        </p>
      </div>
    `;

    // Gerar nome do arquivo: CNPJ_YYYYMMDD_HHMMSS.pdf
    const now = new Date();
    const dateStr = now.toLocaleDateString('pt-BR').replace(/\//g, '');
    const timeStr = now.toLocaleTimeString('pt-BR', { hour12: false }).replace(/:/g, '');
    const fileName = `${result.cnpj}_${dateStr}_${timeStr}.pdf`;

    // Configurações do PDF
    const options = {
      margin: 10,
      filename: fileName,
      image: { type: 'jpeg' as const, quality: 0.98 },
      html2canvas: { scale: 2, useCORS: true },
      jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' as const }
    };

    // Gerar e baixar o PDF
    html2pdf().set(options).from(element).save();
  };

  return (
    <div
      style={{
        backgroundColor: "white",
        minHeight: "100vh",
        padding: "40px 20px",
      }}
    >
      <div style={{ maxWidth: "800px", margin: "0 auto" }}>
        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: "30px" }}>
          <img
            src="/logo.png"
            alt="Principia Logo"
            style={{ height: "80px", width: "auto" }}
          />
        </div>

        {/* Título */}
        <h1
          style={{
            color: "black",
            fontSize: "32px",
            textAlign: "center",
            marginBottom: "40px",
            fontWeight: "normal",
          }}
        >
          Digite aqui o CNPJ a consultar
        </h1>

        {/* Formulário */}
        <form onSubmit={handleSubmit} aria-label="Formulário de consulta de CNPJ">
          <label htmlFor="cnpj-input" style={{ display: "block", marginBottom: "8px", color: "black", fontSize: "16px" }}>
            CNPJ da empresa
          </label>
          <input
            id="cnpj-input"
            name="cnpj"
            type="text"
            value={cnpj}
            onChange={handleCNPJChange}
            placeholder="00.000.000/0000-00"
            maxLength={18}
            disabled={loading}
            aria-label="Digite o CNPJ com 14 dígitos"
            aria-required="true"
            aria-invalid={error ? "true" : "false"}
            aria-describedby={error ? "error-message" : undefined}
            style={{
              width: "100%",
              padding: "15px",
              fontSize: "18px",
              border: "2px solid black",
              borderRadius: "4px",
              marginBottom: "20px",
              boxSizing: "border-box",
              color: "black",
              backgroundColor: "white",
            }}
          />

          <button
            type="submit"
            disabled={loading || cnpj.length < 14}
            aria-label={loading ? `${loadingStep || "Analisando CNPJ..."}` : "Analisar CNPJ"}
            aria-busy={loading}
            style={{
              width: "100%",
              padding: "15px",
              fontSize: "18px",
              backgroundColor: loading ? "#ccc" : "black",
              color: "white",
              border: "none",
              borderRadius: "4px",
              cursor: loading ? "not-allowed" : "pointer",
              fontWeight: "bold",
            }}
          >
            {loading ? (loadingStep || "Analisando...") : "Analisar CNPJ"}
          </button>
        </form>

        {/* Loading Step Indicator */}
        {loading && loadingStep && (
          <div
            role="status"
            aria-live="polite"
            aria-atomic="true"
            style={{
              marginTop: "20px",
              padding: "15px",
              backgroundColor: "#e3f2fd",
              border: "1px solid #2196f3",
              borderRadius: "4px",
              color: "#1565c0",
              textAlign: "center",
              fontSize: "14px",
            }}
          >
            <div style={{ marginBottom: "8px" }}>⏳ {loadingStep}</div>
            <div
              style={{
                width: "100%",
                height: "4px",
                backgroundColor: "#bbdefb",
                borderRadius: "2px",
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: "100%",
                  height: "100%",
                  backgroundColor: "#2196f3",
                  animation: "loading 1.5s ease-in-out infinite",
                }}
              />
            </div>
            <style jsx>{`
              @keyframes loading {
                0% { transform: translateX(-100%); }
                50% { transform: translateX(0%); }
                100% { transform: translateX(100%); }
              }
            `}</style>
          </div>
        )}

        {/* Erro */}
        {error && (
          <div
            id="error-message"
            role="alert"
            aria-live="assertive"
            style={{
              marginTop: "20px",
              padding: "15px",
              backgroundColor: "#ffebee",
              border: "1px solid #f44336",
              borderRadius: "4px",
              color: "#c62828",
            }}
          >
            <div style={{ marginBottom: "10px" }}>
              ❌ {error}
            </div>

            {/* Links de ajuda baseados no tipo de erro */}
            <div style={{ fontSize: "14px", marginTop: "10px", borderTop: "1px solid #ffcdd2", paddingTop: "10px" }}>
              {error.includes("inválido") && (
                <div>
                  💡 <strong>Dica:</strong> O CNPJ deve ter 14 dígitos.
                  <a
                    href="https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cadastros/consultas/consulta-cnpj"
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ color: "#d32f2f", textDecoration: "underline", marginLeft: "5px" }}
                  >
                    Consultar CNPJ na Receita Federal
                  </a>
                </div>
              )}
              {error.includes("não encontrado") && (
                <div>
                  💡 <strong>Dica:</strong> Verifique se o CNPJ está correto.
                  <a
                    href="https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cadastros/consultas/consulta-cnpj"
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ color: "#d32f2f", textDecoration: "underline", marginLeft: "5px" }}
                  >
                    Verificar na Receita Federal
                  </a>
                </div>
              )}
              {error.includes("Limite de requisições") && (
                <div>
                  💡 <strong>Dica:</strong> Aguarde alguns instantes antes de fazer uma nova consulta.
                </div>
              )}
              {error.includes("conexão") && (
                <div>
                  💡 <strong>Dica:</strong> Verifique sua conexão com a internet e tente novamente.
                </div>
              )}
              {error.includes("Tempo de resposta excedido") && (
                <div>
                  💡 <strong>Dica:</strong> O servidor pode estar sobrecarregado. Aguarde alguns instantes e tente novamente.
                </div>
              )}
            </div>
          </div>
        )}

        {/* Resultados */}
        {result && (
          <div
            role="region"
            aria-label="Resultado da análise de CNPJ"
            style={{
              marginTop: "40px",
              padding: "30px",
              border: "2px solid black",
              borderRadius: "4px",
              backgroundColor: "white",
            }}
          >
            <h2
              style={{
                color: "black",
                fontSize: "24px",
                marginBottom: "20px",
                borderBottom: "1px solid black",
                paddingBottom: "10px",
              }}
            >
              Resultado da Análise
            </h2>

            {/* Dados da Empresa */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px" }}>
                Dados da Empresa
              </h3>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>CNPJ:</strong> {result.cnpj}
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>Razão Social:</strong>{" "}
                {result.company_data.razao_social}
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>Situação:</strong>{" "}
                {result.company_data.situacao_cadastral}
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>Capital Social:</strong> R${" "}
                {result.company_data.capital_social}
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>Localização:</strong> {result.company_data.municipio}/
                {result.company_data.uf}
              </p>
            </div>

            {/* Classificação */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px" }}>
                Classificação
              </h3>
              <p
                style={{
                  color: result.decision.approved ? "green" : "red",
                  fontSize: "20px",
                  fontWeight: "bold",
                  margin: "10px 0",
                }}
              >
                {result.classification.level}
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                <strong>Score Total:</strong> {Math.min(result.total_score, 100)} pontos
              </p>
              <p style={{ color: "black", margin: "5px 0" }}>
                {result.classification.description}
              </p>
            </div>

            {/* Visualização - Score Total */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px", marginBottom: "20px" }}>
                Visualização do Score
              </h3>

              {/* Grid com Pizza e Trending Badge */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px", marginBottom: "20px" }}>
                {/* Score Total - Gráfico de Pizza */}
                <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px" }}>
                  <h4 style={{ color: "black", fontSize: "16px", marginBottom: "15px", textAlign: "center" }}>
                    Distribuição do Score Total
                  </h4>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie
                        data={[
                          { name: 'Score Obtido', value: Math.min(result.total_score, 100), fill: result.decision.approved ? '#4CAF50' : '#f44336' },
                          { name: 'Score Restante', value: Math.max(0, 100 - Math.min(result.total_score, 100)), fill: '#e0e0e0' }
                        ]}
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        dataKey="value"
                        label={false}
                      >
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                  <p style={{ textAlign: "center", color: "#666", marginTop: "10px", fontSize: "14px" }}>
                    Score: {Math.min(result.total_score, 100)}/100 pontos
                  </p>
                </div>

                {/* Trending Badge (Mock) */}
                <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px", display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}>
                  <h4 style={{ color: "black", fontSize: "16px", marginBottom: "15px", textAlign: "center" }}>
                    Tendência (Preview)
                  </h4>
                  <div style={{
                    fontSize: "48px",
                    fontWeight: "bold",
                    color: result.decision.approved ? '#4CAF50' : '#f44336',
                    marginBottom: "10px"
                  }}>
                    {Math.min(result.total_score, 100)}
                  </div>
                  <div style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "10px",
                    padding: "10px 20px",
                    backgroundColor: "#e3f2fd",
                    borderRadius: "20px",
                    marginBottom: "10px"
                  }}>
                    <span style={{ fontSize: "24px" }}>→</span>
                    <span style={{ color: "#1976d2", fontWeight: "bold" }}>Estável</span>
                  </div>
                  <p style={{ textAlign: "center", color: "#999", fontSize: "12px", fontStyle: "italic" }}>
                    Histórico de tendências disponível em breve
                  </p>
                </div>
              </div>

              {/* Gráfico de Radar */}
              <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px", marginBottom: "20px" }}>
                <h4 style={{ color: "black", fontSize: "16px", marginBottom: "15px", textAlign: "center" }}>
                  Perfil de Risco - Radar das 8 Métricas
                </h4>
                <ResponsiveContainer width="100%" height={400}>
                  <RadarChart data={transformToRadarData(result.risk_metrics)}>
                    <PolarGrid stroke="#ccc" />
                    <PolarAngleAxis
                      dataKey="metric"
                      tick={{ fill: '#333', fontSize: 12 }}
                    />
                    <PolarRadiusAxis
                      angle={90}
                      domain={[0, 100]}
                      tick={{ fill: '#666', fontSize: 10 }}
                    />
                    <Radar
                      name="Desempenho (%)"
                      dataKey="value"
                      stroke={result.decision.approved ? '#4CAF50' : '#f44336'}
                      fill={result.decision.approved ? '#4CAF50' : '#f44336'}
                      fillOpacity={0.6}
                    />
                    <Tooltip />
                    <Legend />
                  </RadarChart>
                </ResponsiveContainer>
                <p style={{ textAlign: "center", color: "#666", marginTop: "10px", fontSize: "14px" }}>
                  Valores mostram o percentual de aproveitamento por métrica (0-100%)
                </p>
              </div>

            </div>

            {/* Justificativa */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px" }}>
                Justificativa
              </h3>
              <p
                style={{
                  color: "black",
                  lineHeight: "1.6",
                  margin: "10px 0",
                  textAlign: "justify",
                }}
              >
                {result.decision.justification}
              </p>
            </div>

            {/* Recomendações */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px" }}>
                Recomendações
              </h3>
              <ul style={{ color: "black", lineHeight: "1.8" }}>
                {result.decision.recommendations.map((rec, idx) => (
                  <li key={idx}>{rec}</li>
                ))}
              </ul>
            </div>

            {/* Métricas Detalhadas */}
            <div style={{ marginBottom: "30px" }}>
              <h3 style={{ color: "black", fontSize: "18px", marginBottom: "15px" }}>
                Métricas Detalhadas
              </h3>
              {Object.entries(result.risk_metrics).map(([key, value]: [string, any]) => (
                <div
                  key={key}
                  style={{
                    margin: "15px 0",
                    padding: "15px",
                    borderLeft: "3px solid #666",
                    backgroundColor: "#f5f5f5",
                    borderRadius: "4px",
                  }}
                >
                  <h4 style={{
                    color: "black",
                    fontSize: "16px",
                    marginBottom: "8px",
                    textTransform: "uppercase"
                  }}>
                    {key.replace(/_/g, ' ').replace(/metric \d+ /i, '')}
                  </h4>
                  <p style={{ color: "black", margin: "5px 0" }}>
                    <strong>Score:</strong> {value.score} | <strong>Peso:</strong> {value.weight} | <strong>Score Ponderado:</strong> {value.weighted_score}
                  </p>
                  <p style={{
                    color: "#555",
                    margin: "8px 0 0 0",
                    lineHeight: "1.5",
                    fontSize: "14px"
                  }}>
                    {value.justification}
                  </p>
                </div>
              ))}
            </div>

            {/* Botão PDF */}
            <button
              onClick={downloadPDF}
              style={{
                width: "100%",
                padding: "15px",
                fontSize: "18px",
                backgroundColor: "black",
                color: "white",
                border: "none",
                borderRadius: "4px",
                cursor: "pointer",
                fontWeight: "bold",
                marginTop: "20px",
              }}
            >
              📄 Salvar em PDF
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
