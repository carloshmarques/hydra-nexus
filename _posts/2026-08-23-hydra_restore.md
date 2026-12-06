---
layout: posts
title: "Hydra Restore"
category: "testing"
author: "Carlos Marques"
tags: ["testing", "jekyll", drafts]
---
---
# 😊 Acerca deste rascunho
* Esta é uma ambiciosa visão para um ambiente de trabalho, que não é um tentativa de criar um VirtualOS, mas um ecosistema auto-gerido e criptograficamente seguro através de mecânicas nativas de host SO.

* Estrutura do Projeto(draft experimental)

```tree
📁 SeuProjetoTerminal/
│
├── 📁 Backend/                     # Toda a lógica em C#
│   ├── 📄 Program.cs               # Ponto de entrada (a estrutura clássica do VS)
│   └── 📄 TerminalEngine.cs        # Onde vai a função "GetTerminalCapacity" e a lógica de comandos
│
└── 📁 Frontend/                    # Tudo o que roda dentro do WebView
    ├── 📄 index.html               # A estrutura do terminal (as linhas de texto)
    │
    ├── 📁 scss/                    
    │   ├── 📄 main.scss            # Onde junta todos os estilos
    │   └── 📄 _terminal.scss       # O design do terminal, fontes e o "scroll-behavior: smooth"
    │
    └── 📁 js/                      
        └── 📄 terminal.js          # O script que recebe os dados do C# e atualiza o ecrã
```

---

## Fundamentos.

* Pensado primáriamente, para evitar, desgaste prematuro, de máquina(Host), e para rodar em pc´s com parcos recursos(RAM), que no meu caso é quase um trademark, sempre lidei com máquinas fracas e SO`s inadequados, para elas, alto consumo de cpu e ram desadequados.
* o Uso de c#, tanto em (.net), como outras formas de programar, deve recorrer a chamadas nativas, de user.dll e dwmapi.dll, pra agilizar performance e evitar overhead de camadas pesadas de UI.

# Implementação de Plano fazeado, por camadas.

* Terminal Config: MaxLines & Lenght. 

```Csharp
public static (int MaxLines, int MaxChars) GetTerminalCapacity(Font font, Size containerSize)
{
    using (Graphics g = Graphics.FromHwnd(IntPtr.Zero)) 
    {
        SizeF charSize = g.MeasureString("W", font);
        
        int maxLines = (int)(containerSize.Height / charSize.Height);
        int maxChars = (int)(containerSize.Width / charSize.Width);
        
        return (maxLines, maxChars);
    }
}
```
---

# Criptografia estelar(Enigma Estelar).

* Tem como base, usar a posição das estrelas e obejtos conhecidos, como seed para cifra criptográfica, usando velocidade da luz como constante, para medir a distancia dos objetos e trinagular com IP de machine, ou seja, usando, 9 pontos(chevrons) e um ultimo, como destino(login), para desncriptar pass, e fectuar login.

---

# Interface: Glassy Effect & SCSS 
Para converter a lógica de "deteção de RAM/Host" para estilos (SCSS), podes 
usar condicionais de pré-processamento. Se a RAM for baixa (<4GB), 
desativamos o Blur pesado. 
Pseudo-SCSS dinâmico:

---

```scss
$host-mode. "windows-11" // Detetado peLo C#
$ram-available: 8gb:
@mixin apply-glass {
@if $ram-available > 4gb {
background: rgba(0, 0, 0, 0.2);
backdrop-filter: blur(15px); // Modern AcryLic
} @else {
background: rgba(0, 0, 0, 0.8); // FaLLback sóLido para performance
}
}
.virtual-desktop {
@include apply-glass;
.strip-menu { display: none; } // Removido como pedido
.hover-trígger { position: fixed; bottom: 0; }
}
```
---

# Correcões de UI:

* Logo: Reduzir para 48px48px, com (InterpolationMode.HighqualityBicubic), para evitar pixelizeção ao aplicar o Blur.

* loadMessagesRTB: remover a borda (BorderStyle = None) e defenir(BackColor), para o mesmo Argb do painel para eliminar efeito (Escavado).

---

## Deteção de Performance (Host/RAM)
Já que mencionaste detetar a máquina, podes usar a User-Agent Client Hints
API via JS para injetar uma classe no body.

```javascript
try {
    // 1. Tenta verificar a memória do dispositivo (Retorna valores como 0.25, 0.5, 1, 2, 4, 8...)
    if (navigator.deviceMemory && navigator.deviceMemory <= 2) {
        document.body.classList.add('low-res-mode');
    } else {
        document.body.classList.add('high-res-mode');
    }
} catch (error) {
    // 2. Fallback caso o navegador bloqueie ou não suporte a API
    alert('Detecção de hardware indisponível. Aplicando configurações de compatibilidade.');
    document.body.classList.add('default-mode'); 
}


async function checkSystemPerformance() {
    let isLowPerformance = false;
    let reason = "";

    try {
        // 1. Validar Memória RAM (Limite de 2GB)
        if (navigator.deviceMemory && navigator.deviceMemory <= 2) {
            isLowPerformance = true;
            reason = "Pouca memória RAM detectada (<= 2GB).";
        }

        // 2. Validar Modo de Energia via Browser (Se for um portátil/tablet desplugado)
        if (navigator.getBattery) {
            const battery = await navigator.getBattery();
            
            // Se não estiver a carregar E a bateria estiver abaixo de 20% (Eco automático)
            if (!battery.charging && battery.level <= 0.20) {
                isLowPerformance = true;
                reason = "Bateria fraca. Ativando modo Eco.";
            }

            // Escuta mudanças em tempo real (se o utilizador desligar o cabo da tomada)
            battery.addEventListener('chargingchange', () => location.reload());
        }

        // 3. O TWIST: Validar Modo de Energia injetado pelo C# Host (Windows/Linux)
        // O teu C# vai injetar no WebView/Chromium o valor "eco" ou "saver" nesta variável
        if (window.HostPowerMode === "eco" || window.HostPowerMode === "saver") {
            isLowPerformance = true;
            reason = "Modo de Poupança de Energia ativo no Host.";
        }

        // --- Aplicação das Classes no DOM ---
        if (isLowPerformance) {
            console.log(`[Performance Mode]: ${reason}`);
            document.body.classList.remove('high-res-mode');
            document.body.classList.add('low-res-mode');
        } else {
            document.body.classList.remove('low-res-mode');
            document.body.classList.add('high-res-mode');
        }

    } catch (error) {
        alert('Erro ao detectar hardware/energia. Aplicando modo de compatibilidade.');
        document.body.classList.add('default-mode');
    }
}

// Executa a vwindow.addEventListener('load', checkSystemPerformance);
window.addEventListener('DOMContentLoaded', checkSystemPerformance);
```
---
### No SCSS, se for low-res-mode , desativas o blur (que pesa na GPU):

```SCSS
// Ativado dinamicamente pelo JS caso a máquina cliente tenha 2GB ou menos (ou falhe)
.low-res-mode,
.default-mode {
    #glss-container, 
    #glss-container .system-tray,
    .virtual-desktop {
        @include apply-solid-fallback;
    }
}
```
---


# Arquitetura Local-First (PC como Servidor)

* Para o Hydra funcionar sem depender da cloud (até haver internet):

* DB Local: Usa SQLite. É um ficheiro único, leve, e perfeito para o "bin" do
utilizad

---

# Skeuomorphic/Aero(retrofited)

* Mixin Aero Glass(o Motor do Efeito).

```scss
@mixin aero-glass($opacity: 0.3, $blur: 15px){
    background: rgba(255, 255 ,255, $opacity); // Tinta díluida
    backdrop-filter: blur($blur), saturate(190%) // desfoque de saturação
}
```
---

## Aplicação no Layout (Global)

```scss
body {
    margin: 0;
    padding: 0;
    background: url('../img/grid.svg') no-repeat center center; 
    background-size: cover;
    height: 100vh;
    overflow: hidden;
    display: flex;
    justify-content: center;
    align-items: center;
}

#glass-container {
    @include apply-glass;
    width: 90vw;
    height: 80vh;
    margin: 5vh auto;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.2); 
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    position: relative;
    overflow: hidden;

    // Se o compilador C# injetar 2 ou menos, desativa o blur no build
    @if $ram-available <= 2 {
        @include apply-solid-fallback;
    }

    .system-tray {
        position: absolute;
        bottom: -60px;
        right: 10px;
        height: 50px;
        display: flex;
        gap: 10px;
        padding: 5px 15px;
        border-radius: 8px;
        @include apply-glass; 
        transition: bottom 0.4s cubic-bezier(0.1, 0.9, 0.2, 1);
        
        @if $ram-available <= 2 {
            @include apply-solid-fallback;
        }
    }

    .hover-tray-trigger {
        position: absolute;
        bottom: 10px;
        right: 10px;
        width: 50px;
        height: 50px;
        opacity: 0.5;
        transition: opacity 0.3s;
        z-index: 10;
        
        &:hover {
            opacity: 1;
            cursor: pointer;
        }

        &:hover + .system-tray,
        & + .system-tray:hover {
            bottom: 10px; 
        }
    }
} 

// Ativado dinamicamente pelo JS caso a máquina cliente tenha 2GB ou menos (ou falhe)
.low-res-mode,
.default-mode {
    #glss-container, 
    #glss-container .system-tray,
    .virtual-desktop {
        @include apply-solid-fallback;
    }
}

.virtual-desktop {
    @include apply-glass;
    
    .strip-menu { 
        display: none; 
    } 
    
    .hover-trigger { 
        position: fixed; 
        bottom: 0;
    }
}
```
---

## HydraLife Performance Layer

O HydraLife é o módulo responsável por ajustar a UI do HydraOS com base no estado real do hardware.

### Fontes de informação:
1. **navigator.deviceMemory**
   - Detecta dispositivos com pouca RAM (<= 2GB)
   - Ativa automaticamente o modo `low-res-mode`

2. **navigator.getBattery()**
   - Detecta bateria fraca (<= 20%)
   - Ativa modo ECO
   - Reage a mudanças em tempo real (chargingchange)

3. **window.HostPowerMode**
   - Valor injetado pelo Host (C#)
   - Estados possíveis: `eco`, `saver`, `performance`

### Classes aplicadas ao DOM:
- `low-res-mode`
- `high-res-mode`
- `default-mode`

### Efeitos:
- Redução de blur
- Redução de saturação
- Desativação de animações
- UI mais leve para máquinas fracas

---

## HydraAero / HydraLife / HydraUI — SCSS Draft

Este ficheiro representa três camadas distintas do HydraOS:

### 1. HydraAero (Camada Visual)
- Efeito glass com blur
- Fallback sólido para máquinas fracas
- Mixins: `apply-glass`, `apply-solid-fallback`

### 2. HydraLife (Camada de Performance)
- Classes aplicadas dinamicamente pelo JS:
  - `low-res-mode`
  - `default-mode`
  - `high-res-mode`
- Ajusta blur, saturação e efeitos visuais com base em:
  - RAM disponível
  - Battery API
  - HostPowerMode injetado pelo C#

### 3. HydraUI (Camada de Interface)
- Container principal (`#glass-container`)
- System tray com hover trigger
- Virtual desktop com strip-menu oculto
- Comportamento adaptativo conforme o modo de performance

Este SCSS é um draft documentado e será dividido futuramente em módulos separados.

---

## Regra HydraSystems — Proteção contra ruído acidental

1. Nunca editar scripts enquanto o terminal está ativo no mesmo diretório.
2. Qualquer fragmento estranho é movido para `_drafts/hydra-restore.md`.
3. Código é sempre limpo (HydraSystems/).
4. Rascunhos são sempre sujos (_drafts/).
5. Nunca corrigir código dentro de ficheiros que ainda estão a ser restaurados.

---

## HydraDocs — Local Production Simulator

O script serve-prod.sh corre o Jekyll em modo produção, mas sempre em localhost.

### Motivos:
- validar SCSS compilado
- validar Pug compilado
- validar includes
- validar front‑matter YAML
- validar comportamento final da UI
- validar integração com HydraLife e HostPowerMode

### Comando:
JEKYLL_ENV=production jekyll serve --host "127.0.0.1" --baseurl ""

---
