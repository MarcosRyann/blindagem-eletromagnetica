# Simulador de Blindagem Eletromagnética

Aplicação interativa desenvolvida em Python para estudo, visualização e análise de fenômenos relacionados à **blindagem eletromagnética**.

O projeto reúne modelos numéricos e analíticos em uma interface organizada em três módulos complementares. A proposta é explorar como ondas eletromagnéticas interagem com barreiras condutoras, como as propriedades dos materiais influenciam a atenuação e como a geometria de cabos blindados afeta o acoplamento de interferências.

Mais do que observar o comportamento de um material metálico isolado, o simulador permite investigar um aspecto fundamental dos sistemas reais: **aberturas, descontinuidades e características construtivas podem comprometer significativamente o desempenho de uma blindagem.**

## Visão geral

O simulador está organizado em três abas, estruturadas para apresentar diferentes aspectos do problema:

| Módulo | Abordagem | O que permite investigar |
|---|---|---|
| **1. Onda × Barreira** | FDTD 2D | Propagação, reflexão, absorção e vazamento por aberturas. |
| **2. Material (R + A + B)** | Modelo de Schelkunoff | Influência do material, da espessura e do tipo de fonte na eficiência estimada de uma chapa condutora. |
| **3. Cabo blindado** | Impedância de transferência e análise de campo | Influência da geometria, das aberturas da malha e da construção do cabo no acoplamento de interferências. |

Cada módulo aborda uma escala diferente do problema: a interação da onda com uma barreira, o comportamento eletromagnético de uma chapa contínua e a aplicação desses conceitos em estruturas de cabos.

## Funcionalidades

### 1. Onda × Barreira - propagação eletromagnética

Simulação bidimensional da propagação de ondas eletromagnéticas pelo método **FDTD (Finite-Difference Time-Domain)**, considerando o modo TMz.

Permite investigar:

- Propagação de ondas em um domínio bidimensional.
- Reflexão em superfícies condutoras.
- Interação com barreiras metálicas e isolantes.
- Influência de aberturas e descontinuidades.
- Comparação entre metal ideal e metal com perdas.
- Variação da espessura da barreira.
- Análise do campo registrado no ponto receptor.

A aplicação disponibiliza fontes do tipo onda plana e fonte pontual, além de cenários de comparação com e sem barreira.

**Métrica apresentada:** atenuação relativa em decibéis, calculada pela comparação entre o valor RMS do campo recebido na condição de referência livre e o valor RMS no cenário analisado.

\[
A_{\mathrm{rel}} =
20\log_{10}\left(
\frac{RMS_{\mathrm{livre}}}
{RMS_{\mathrm{atual}}}
\right)
\]

O resultado depende da posição do receptor e da configuração da simulação. A presença de aberturas pode permitir vazamento do campo e, em determinadas condições, produzir ressonâncias que elevam o campo em regiões específicas.

**Importante:** o modelo utiliza unidades e frequência normalizadas. Portanto, seus resultados são destinados à interpretação qualitativa dos fenômenos, não à representação direta de uma faixa real de telefonia ou de uma instalação específica.

### 2. Material (R + A + B) - eficiência de blindagem

Este módulo utiliza o modelo de Schelkunoff para estimar a eficiência de blindagem de uma chapa condutora contínua, considerando três contribuições:

- **R - Reflection (Reflexão):** parcela associada à reflexão da onda nas interfaces do material.
- **A - Absorption (Absorção):** atenuação do campo durante sua propagação no interior do condutor.
- **B - Multiple Reflection Correction (Correção por múltiplas reflexões):** contribuição associada às reflexões sucessivas dentro da estrutura.

A eficiência estimada é expressa por:

\[
SE = R + A + B
\]

A ferramenta permite comparar diferentes materiais e espessuras, além de selecionar diferentes condições de incidência:

- Onda plana;
- Campo elétrico próximo;
- Campo magnético próximo.

A distinção entre os tipos de fonte é importante porque a impedância de onda depende das condições de propagação e da distância em relação à fonte. Assim, o comportamento da blindagem pode variar conforme o regime de campo considerado.

**Parâmetros investigados:**

- Material e propriedades eletromagnéticas;
- Condutividade elétrica;
- Permeabilidade magnética;
- Espessura da chapa;
- Tipo de fonte eletromagnética;
- Frequência de operação.

O módulo permite observar como reflexão e absorção contribuem conjuntamente para a atenuação estimada.

**Interpretação:** os valores representam uma estimativa teórica para uma chapa idealizada, contínua e sem furos, emendas ou descontinuidades. Não correspondem a medições laboratoriais nem garantem o mesmo desempenho em uma estrutura real.

### 3. Cabo blindado - geometria e impedância de transferência

Este módulo aproxima o estudo da aplicação prática em cabos coaxiais e pares trançados blindados.

A interface oferece visualização da estrutura dos cabos, representação do corte transversal e análise da influência das aberturas da blindagem sobre o acoplamento eletromagnético.

**Funcionalidades principais:**

- Visualização da construção dos cabos;
- Representação de cortes transversais;
- Visualização do campo eletromagnético nas proximidades das aberturas;
- Comparação entre diferentes arquiteturas de blindagem;
- Cálculo da impedância de transferência;
- Comparação da resposta em frequência das construções disponíveis;
- Estimativa da tensão de ruído induzida segundo uma condição de referência.

As arquiteturas disponíveis incluem:

| Arquitetura | Construção |
|---|---|
| U/UTP | Sem blindagem metálica global ou individual dos pares. |
| F/UTP | Folha metálica envolvendo o conjunto dos pares. |
| U/FTP | Folhas metálicas individuais envolvendo os pares. |
| SF/UTP | Blindagem geral em folha e malha metálica. |
| S/FTP | Malha metálica geral e folhas individuais nos pares. |
| Coaxial | Condutor central, dielétrico e blindagem metálica externa. |

A análise utiliza a impedância de transferência:

\[
Z_t = Z_d + j\omega L_t
\]

Em que:

- \(Z_d\): contribuição associada à difusão do campo pela parede condutora;
- \(L_t\): indutância de transferência equivalente, associada principalmente ao acoplamento pelas aberturas;
- \(\omega\): frequência angular;
- \(j\): unidade imaginária.

O modelo considera duas contribuições:

**Difusão pela parede condutora:** representada por \(Z_d\), cuja contribuição diminui quando a espessura da camada condutora se torna maior que a profundidade de penetração.

**Vazamento pelas aberturas:** representado pela contribuição indutiva \(j\omega L_t\). Sua influência aumenta com a frequência, de acordo com as hipóteses adotadas.

O gráfico de \(Z_t\) permite comparar o comportamento das diferentes construções ao longo da frequência. A impedância de transferência é uma grandeza importante para avaliar o acoplamento de interferências entre o exterior da blindagem e o circuito protegido.

#### Visualização do campo nas aberturas

O corte transversal utiliza a solução da equação de Laplace para representar o campo na seção do cabo, considerando um campo externo uniforme e a aproximação de que as dimensões transversais do cabo são pequenas em relação ao comprimento de onda.

Essa representação permite observar:

- A influência de uma folha metálica contínua;
- A penetração do campo pelas aberturas de uma malha;
- A distribuição espacial do campo no interior da seção;
- As diferenças geométricas entre as construções.

A representação é eletrostática ou quase-estática no sentido da aproximação utilizada: ela destaca o efeito geométrico das aberturas, não a solução completa de propagação eletromagnética em um cabo.

#### Estimativa do ruído induzido

Para facilitar a interpretação, a ferramenta utiliza uma condição de referência de corrente na blindagem de 1 A e comprimento de 1 m:

\[
V_{\mathrm{ruído}} =
|Z_t|\cdot 1\,A\cdot 1\,m
\]

Essa convenção permite relacionar a impedância de transferência à tensão de ruído estimada. O valor é uma referência de cálculo, não uma previsão universal do ruído em qualquer instalação.

**Observação:** U/UTP e U/FTP não possuem impedância de transferência global de blindagem na modelagem apresentada, pois não possuem uma tela metálica externa contínua envolvendo o conjunto.

## Modelos físicos e aproximações

O simulador reúne diferentes abordagens, cada uma com uma finalidade específica:

| Abordagem | Aplicação |
|---|---|
| FDTD 2D | Visualização da propagação e interação da onda com barreiras. |
| Modelo de Schelkunoff | Estimativa de reflexão, absorção e múltiplas reflexões em chapas condutoras. |
| Profundidade de penetração | Análise do efeito da frequência e das propriedades do material. |
| Equação de Laplace | Representação do campo na seção transversal do cabo. |
| Impedância de transferência | Estimativa do acoplamento de interferências através da blindagem. |

Os modelos são complementares, mas não representam uma única simulação eletromagnética tridimensional integral. Cada resultado deve ser interpretado de acordo com as hipóteses da abordagem correspondente.

## Parâmetros e hipóteses adotados

Algumas aproximações são necessárias para tornar os fenômenos acessíveis à investigação e à comparação.

**Materiais:** são utilizados valores representativos de propriedades eletromagnéticas. A permeabilidade relativa de materiais como aço e mu-metal é tratada como constante, servindo como aproximação de ordem de grandeza, sem reproduzir sua dependência real com frequência, intensidade de campo ou condições magnéticas.

**Impedância de transferência:** os valores de indutância equivalentes \(L_t\) são estimativas didáticas, não resultados de medições de cabos comerciais.

Valores adotados:

| Configuração | Indutância equivalente adotada |
|---|---:|
| Folha metálica | 0,5 nH/m |
| Malha metálica | \(6(1-c)\) nH/m |
| Folha + malha | 0,1 nH/m |

Em que \(c\) representa a cobertura da malha, expressa como fração entre 0 e 1. Para construções com folha individual por par, aplica-se adicionalmente um fator de redução de 20% na contribuição equivalente, conforme a hipótese adotada na ferramenta.

**Corrente de referência:** a estimativa de ruído utiliza 1 A e 1 m como convenção para permitir a comparação entre configurações.

## Limitações do modelo

O simulador possui finalidade didática, investigativa e comparativa. Seus resultados não substituem medições laboratoriais ou ensaios normatizados.

Entre as principais limitações estão:

- A primeira aba utiliza um domínio bidimensional e frequência normalizada.
- A segunda aba considera uma chapa contínua e idealizada, sem furos, emendas ou imperfeições de contato.
- A terceira aba utiliza valores equivalentes para representar efeitos de malhas e folhas metálicas.
- Não são modeladas integralmente terminações, conectores, aterramento e condições reais de instalação.
- Não são incluídos o acoplamento entre pares nem os efeitos do trançamento e da recepção diferencial.
- Os valores de \(L_t\) são aproximações didáticas e não medições de impedância de transferência.

Para caracterizar o desempenho de cabos reais, é necessário recorrer a medições apropriadas, como as previstas na série IEC 62153-4, observando a parte e o procedimento aplicáveis ao ensaio.

## Instalação e execução

### Requisitos

- Python instalado no sistema;
- Dependências descritas em `requirements.txt`;
- Ambiente Windows ou outro sistema compatível com as bibliotecas utilizadas.

### Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
cd NOME_DO_REPOSITORIO
```

Substitua `URL_DO_REPOSITORIO` pelo endereço deste projeto no GitHub.

### Instalar as dependências

No Windows, pelo PowerShell:

```powershell
py -m pip install -r requirements.txt
```

### Executar o simulador

```powershell
py blindagem_fdtd.py
```

## Controles da aplicação

| Tecla | Ação |
|---|---|
| `1` | Abre a aba Onda × Barreira. |
| `2` | Abre a aba Material (R + A + B). |
| `3` | Abre a aba Cabo blindado. |
| `Espaço` | Pausa ou retoma a simulação. |
| `R` | Reinicia a simulação. |
| `F` | Alterna o modo de tela cheia. |

Os controles podem ser utilizados durante a exploração dos cenários.

## Verificação dos modelos e geração de capturas

O projeto inclui scripts auxiliares para conferência e documentação dos resultados.

**Verificar fórmulas e comportamento do FDTD:**

```powershell
py verificar.py
```

O script realiza verificações numéricas das expressões e do comportamento previsto para os modelos implementados.

**Gerar imagens da aplicação:**

```powershell
py gerar_capturas.py
```

As capturas são salvas no diretório:

```text
capturas/
```

## Estrutura do projeto

```text
.
├── blindagem_fdtd.py
├── verificar.py
├── gerar_capturas.py
├── requirements.txt
│
└── blindagem/
    ├── fisica.py
    ├── cabos.py
    ├── fdtd.py
    ├── eletrostatica.py
    ├── desenho_cabo.py
    ├── aba_*.py
    ├── app.py
    └── ui.py
```

**Principais responsabilidades:**

| Arquivo | Responsabilidade |
|---|---|
| `blindagem_fdtd.py` | Ponto de entrada da aplicação. |
| `fisica.py` | Modelos de reflexão, absorção e múltiplas reflexões. |
| `cabos.py` | Construções de cabos e cálculo de impedância de transferência. |
| `fdtd.py` | Implementação da simulação FDTD bidimensional. |
| `eletrostatica.py` | Cálculo do campo na seção transversal dos cabos. |
| `desenho_cabo.py` | Representações visuais das estruturas de cabos. |
| `aba_*.py` | Interfaces dos módulos. |
| `app.py` e `ui.py` | Organização e componentes da interface. |

## Referências técnicas

As implementações e aproximações utilizadas têm como referências de consulta:

- OTT, H. W. *Electromagnetic Compatibility Engineering*. Wiley, 2009. Capítulo 6.
- SCHELKUNOFF, S. A. The electromagnetic theory of coaxial transmission lines and cylindrical shields. *Bell System Technical Journal*, 1934.
- VANCE, E. F. *Coupling to Shielded Cables*. Wiley, 1978.
- IEC 62153-4. Série de normas sobre métodos de ensaio de cabos metálicos e medição de impedância de transferência.
- BICSI. *Information Technology Systems Installation Methods Manual*.
- Dätwyler IT Infra. Documentação técnica sobre construção e designação de cabos de comunicação.

As edições, partes e condições de aplicação das referências normativas devem ser verificadas antes de sua utilização em trabalhos técnicos ou ensaios formais.

## Contexto e objetivo do projeto

Este simulador surgiu no contexto de um estudo sobre blindagens eletromagnéticas, reunindo fundamentação teórica, demonstração prática e modelagem computacional.

A aplicação foi desenvolvida para facilitar a compreensão de fenômenos que frequentemente são apresentados apenas por meio de equações, permitindo explorar visualmente diferentes materiais, frequências, espessuras e construções de cabos.

O projeto permanece aberto a melhorias, discussões e contribuições que ampliem sua capacidade de representação e análise.

## Contribuições

Sugestões, correções, melhorias nos modelos físicos, novas arquiteturas de cabos e aprimoramentos da interface são bem-vindos.

Para contribuir:

1. Faça um fork do repositório.
2. Crie uma branch para sua alteração.
3. Implemente e teste a melhoria.
4. Envie um Pull Request com uma descrição objetiva das mudanças.

Relatos de erros, dúvidas e sugestões também podem ser registrados na seção **Issues** do repositório.

---

Desenvolvido com Python para estudo, experimentação e investigação de blindagem eletromagnética.




## Licença

Este projeto está disponibilizado sob a licença MIT.

Você pode utilizar, estudar, modificar e distribuir o código,
inclusive em projetos derivados e comerciais, desde que
mantenha os avisos de direitos autorais e a licença original.

Consulte o arquivo [LICENSE](LICENSE) para conhecer os
termos completos.
