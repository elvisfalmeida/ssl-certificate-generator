# 🔐 Gerador de Certificados SSL com Cloudflare DNS
# 🔐 SSL Certificate Generator with Cloudflare DNS

[![Python](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Let's Encrypt](https://img.shields.io/badge/Let's%20Encrypt-Certificates-orange.svg)](https://letsencrypt.org/)
[![Cloudflare](https://img.shields.io/badge/Cloudflare-DNS-yellow.svg)](https://www.cloudflare.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

[🇧🇷 Português](#português) | [🇺🇸 English](#english)

---

## Português

Gerador automático de certificados SSL/TLS usando Let's Encrypt com validação DNS via Cloudflare. Suporta Windows e Linux, com geração de arquivos PFX para IIS/Windows Server.

### 📋 Índice

- [Funcionalidades](#-funcionalidades)
- [Requisitos](#-requisitos)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Uso](#-uso)
- [API Token vs Global API Key](#-api-token-vs-global-api-key)
- [Formatos de Arquivo](#-formatos-de-arquivo)
- [Automação](#-automação)
- [Solução de Problemas](#-solução-de-problemas)
- [Boas Práticas de Segurança](#-boas-práticas-de-segurança)

### ✨ Funcionalidades

- ✅ **Geração automática de certificados SSL** via Let's Encrypt
- ✅ **Validação DNS via Cloudflare** (sem necessidade de abrir portas/NAT)
- ✅ **Suporte para múltiplos domínios** e wildcards
- ✅ **Conversão para PFX/PKCS12** (IIS, Apache Tomcat, Exchange, etc.)
- ✅ **Renovação automática** antes da expiração
- ✅ **Modo Staging** para testes sem gastar rate limits
- ✅ **Multi-plataforma** (Windows, Linux, macOS)
- ✅ **Interface interativa** em menu
- ✅ **Logs detalhados** para troubleshooting

### 📦 Requisitos

#### Requisitos do Sistema

- **Python 3.7+**
- **pip** (gerenciador de pacotes Python)
- **Conexão com internet**
- **Conta Cloudflare** com domínio configurado

#### Dependências Python

```bash
certbot>=2.0.0
certbot-dns-cloudflare>=2.0.0
cloudflare>=2.0.0
cryptography>=3.0  # Para conversão PFX
```

### 🚀 Instalação

#### 1. Clone o Repositório

```bash
git clone https://github.com/elvisfalmeida/ssl-certificate-generator.git
cd ssl-certificate-generator
```

#### 2. Instale o Python (se necessário)

##### Windows
```powershell
# Usando winget
winget install Python.Python.3.11

# Ou baixe de python.org
# https://www.python.org/downloads/
```

##### Linux/Ubuntu
```bash
sudo apt update
sudo apt install python3 python3-pip
```

##### macOS
```bash
brew install python3
```

#### 3. Execute o Script

```bash
python gerar_ssl.py
# ou
python3 gerar_ssl.py
```

O script instalará automaticamente as dependências necessárias na primeira execução.

### ⚙️ Configuração

#### Estrutura do Arquivo de Configuração

O script cria um arquivo `ssl-config.json` com a seguinte estrutura:

```json
{
  "cloudflare_api_token": "seu-token-api-aqui",
  "cloudflare_email": "",
  "cloudflare_api_key": "",
  "certificate_path": "C:\\Certificates",
  "contact_email": "admin@exemplo.com",
  "key_size": 2048,
  "staging": false
}
```

#### Parâmetros de Configuração

| Parâmetro | Descrição | Obrigatório | Padrão |
|-----------|-----------|-------------|--------|
| `cloudflare_api_token` | Token API da Cloudflare (recomendado) | Sim* | - |
| `cloudflare_email` | Email para autenticação com Global API Key | Sim** | - |
| `cloudflare_api_key` | Cloudflare Global API Key | Sim** | - |
| `certificate_path` | Diretório para armazenar certificados | Sim | `C:\Certificates` (Windows)<br>`/etc/certificates` (Linux) |
| `contact_email` | Email para notificações do Let's Encrypt | Sim | - |
| `key_size` | Tamanho da chave RSA em bits | Não | 2048 |
| `staging` | Usar ambiente de teste do Let's Encrypt | Não | false |

\* Obrigatório se não usar Global API Key  
\** Obrigatório se não usar API Token

### 📖 Uso

#### Menu Interativo

Execute o script para acessar o menu interativo:

```bash
python gerar_ssl.py
```

##### Opções do Menu:

1. **Instalar dependências** - Instala pacotes Python necessários
2. **Gerar novo certificado** - Cria certificado SSL para domínios
3. **Renovar certificados** - Renova certificados existentes
4. **Listar certificados** - Mostra todos os certificados gerados
5. **Configurar credenciais** - Configura autenticação Cloudflare
6. **Criar tarefa de renovação** - Configura renovação automática (Windows)
7. **Modo Staging** - Alterna modo de teste
8. **Converter para PFX** - Converte formato PEM para PFX
9. **Sair**

#### Exemplos de Uso

##### Domínio Único
```
Digite os domínios: exemplo.com.br
```

##### Múltiplos Domínios
```
Digite os domínios: exemplo.com.br, www.exemplo.com.br, api.exemplo.com.br
```

##### Certificado Wildcard
```
Digite os domínios: *.exemplo.com.br, exemplo.com.br
```

### 🔑 API Token vs Global API Key

#### Opção 1: API Token (Recomendado) ✅

Mais seguro com permissões limitadas.

##### Como criar um API Token:

1. Acesse o [Painel da Cloudflare](https://dash.cloudflare.com/profile/api-tokens)
2. Clique em **"Create Token"**
3. Use o template **"Edit zone DNS"** ou crie personalizado com:
   - **Permissões:**
     - `Zone → DNS → Edit`
     - `Zone → Zone → Read`
   - **Recursos de Zona:**
     - `Include → Specific zone → seu-dominio.com.br`
4. Clique em **"Continue to summary"**
5. Clique em **"Create Token"**
6. Copie o token gerado

##### Configuração:
```json
{
  "cloudflare_api_token": "Vx7bwah6WqyQPseu3A_eTu9u8XbmKvJvp2H3yjR4",
  "cloudflare_email": "",
  "cloudflare_api_key": ""
}
```

#### Opção 2: Global API Key ⚠️

Menos seguro com acesso total à conta.

##### Como obter a Global API Key:

1. Acesse o [Painel da Cloudflare](https://dash.cloudflare.com/profile/api-tokens)
2. Em **"API Keys"**, encontre **"Global API Key"**
3. Clique em **"View"**
4. Digite sua senha
5. Copie a chave

##### Configuração:
```json
{
  "cloudflare_api_token": "",
  "cloudflare_email": "seu-email@exemplo.com",
  "cloudflare_api_key": "c2547eb745079dac9320b638f5e225cf483cc5cfdda41"
}
```

### 📁 Formatos de Arquivo

#### Arquivos Gerados

O script gera os seguintes arquivos no diretório de certificados:

```
certificate_path/
├── config/
│   └── live/
│       └── exemplo.com.br/
│           ├── cert.pem          # Apenas certificado
│           ├── privkey.pem       # Chave privada
│           ├── fullchain.pem     # Certificado + intermediários
│           ├── chain.pem         # Certificados intermediários
│           └── exemplo.com.br.pfx # Formato PKCS12 (se convertido)
├── work/                         # Diretório de trabalho do Certbot
└── logs/                         # Logs do Certbot
```

#### Uso dos Formatos

| Arquivo | Formato | Usado por |
|---------|---------|-----------|
| `cert.pem` + `privkey.pem` | PEM | Nginx, Apache, maioria dos servidores web |
| `fullchain.pem` + `privkey.pem` | PEM | Nginx (recomendado) |
| `exemplo.com.br.pfx` | PKCS12/PFX | IIS, Windows, Tomcat, Exchange |

### 🔄 Automação

#### Windows Task Scheduler

Crie uma tarefa de renovação automática:

```bash
# Usando o menu do script
python gerar_ssl.py
# Escolha opção 6

# Ou manualmente com PowerShell
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument '"C:\caminho\para\gerar_ssl.py" --renew'
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
Register-ScheduledTask -TaskName "Renovacao_Certificados_SSL" -Action $action -Trigger $trigger -RunLevel Highest
```

#### Linux Cron

Adicione ao crontab para renovação automática:

```bash
# Editar crontab
crontab -e

# Adicionar verificação diária às 3h
0 3 * * * /usr/bin/python3 /caminho/para/gerar_ssl.py --renew >> /var/log/ssl-renewal.log 2>&1
```

### 🔧 Solução de Problemas

#### Problemas Comuns

##### 1. Limite de Taxa Excedido

**Erro:** `Error creating new order :: too many certificates`

**Solução:** 
- Ative o modo staging (opção 7) para testes
- Aguarde reset do limite (semanal)
- Limites Let's Encrypt: 50 certificados/domínio/semana

##### 2. Timeout de Propagação DNS

**Erro:** `DNS problem: NXDOMAIN`

**Solução:**
- Aumente o tempo de propagação no script
- Verifique se o domínio está configurado na Cloudflare
- Confirme se os registros DNS estão sendo criados

##### 3. Permissão Negada (Linux)

**Erro:** `Permission denied: '/etc/certificates'`

**Solução:**
```bash
sudo python3 gerar_ssl.py
# Ou mude certificate_path para diretório do usuário
```

##### 4. Falha na Conversão PFX

**Erro:** `OpenSSL not found`

**Solução:**
```bash
# Windows
winget install OpenSSL.OpenSSL

# Linux
sudo apt install openssl

# O script usará Python cryptography como fallback
```

### 🔒 Boas Práticas de Segurança

1. **Use API Tokens** ao invés de Global API Keys
2. **Restrinja permissões do API Token** a zonas específicas
3. **Proteja o arquivo de configuração**:
   ```bash
   # Linux/macOS
   chmod 600 ssl-config.json
   
   # Windows (PowerShell como Admin)
   icacls ssl-config.json /inheritance:r /grant:r "$env:USERNAME:(R)"
   ```
4. **Use senhas fortes para PFX** em produção
5. **Ative modo staging** para testes
6. **Renovação regular** de certificados (automatizada)
7. **Monitore datas de expiração**
8. **Faça backup** de certificados e chaves com segurança

---

## English

Automatic SSL/TLS certificate generator using Let's Encrypt with DNS validation via Cloudflare. Supports Windows and Linux, with PFX file generation for IIS/Windows Server.

### 📋 Table of Contents

- [Features](#-features-1)
- [Requirements](#-requirements-1)
- [Installation](#-installation-1)
- [Configuration](#-configuration-1)
- [Usage](#-usage-1)
- [API Token vs Global API Key](#-api-token-vs-global-api-key-1)
- [File Formats](#-file-formats)
- [Automation](#-automation-1)
- [Troubleshooting](#-troubleshooting)
- [Security Best Practices](#-security-best-practices)

### ✨ Features

- ✅ **Automatic SSL certificate generation** via Let's Encrypt
- ✅ **DNS validation via Cloudflare** (no need to open ports/NAT)
- ✅ **Support for multiple domains** and wildcards
- ✅ **PFX/PKCS12 conversion** (IIS, Apache Tomcat, Exchange, etc.)
- ✅ **Automatic renewal** before expiration
- ✅ **Staging mode** for testing without rate limits
- ✅ **Cross-platform** (Windows, Linux, macOS)
- ✅ **Interactive menu** interface
- ✅ **Detailed logs** for troubleshooting

### 📦 Requirements

#### System Requirements

- **Python 3.7+**
- **pip** (Python package manager)
- **Internet connection**
- **Cloudflare account** with configured domain

#### Python Dependencies

```bash
certbot>=2.0.0
certbot-dns-cloudflare>=2.0.0
cloudflare>=2.0.0
cryptography>=3.0  # For PFX conversion
```

### 🚀 Installation

#### 1. Clone the Repository

```bash
git clone https://github.com/elvisfalmeida/ssl-certificate-generator.git
cd ssl-certificate-generator
```

#### 2. Install Python (if needed)

##### Windows
```powershell
# Using winget
winget install Python.Python.3.11

# Or download from python.org
# https://www.python.org/downloads/
```

##### Linux/Ubuntu
```bash
sudo apt update
sudo apt install python3 python3-pip
```

##### macOS
```bash
brew install python3
```

#### 3. Run the Script

```bash
python gerar_ssl.py
# or
python3 gerar_ssl.py
```

The script will automatically install required dependencies on first run.

### ⚙️ Configuration

#### Configuration File Structure

The script creates a `ssl-config.json` file with the following structure:

```json
{
  "cloudflare_api_token": "your-api-token-here",
  "cloudflare_email": "",
  "cloudflare_api_key": "",
  "certificate_path": "C:\\Certificates",
  "contact_email": "admin@example.com",
  "key_size": 2048,
  "staging": false
}
```

#### Configuration Parameters

| Parameter | Description | Required | Default |
|-----------|-------------|----------|---------|
| `cloudflare_api_token` | Cloudflare API Token (recommended) | Yes* | - |
| `cloudflare_email` | Email for Global API Key authentication | Yes** | - |
| `cloudflare_api_key` | Cloudflare Global API Key | Yes** | - |
| `certificate_path` | Directory to store certificates | Yes | `C:\Certificates` (Windows)<br>`/etc/certificates` (Linux) |
| `contact_email` | Email for Let's Encrypt notifications | Yes | - |
| `key_size` | RSA key size in bits | No | 2048 |
| `staging` | Use Let's Encrypt staging environment | No | false |

\* Required if not using Global API Key  
\** Required if not using API Token

### 📖 Usage

#### Interactive Menu

Run the script to access the interactive menu:

```bash
python gerar_ssl.py
```

##### Menu Options:

1. **Install dependencies** - Install required Python packages
2. **Generate new certificate** - Create SSL certificate for domains
3. **Renew certificates** - Renew existing certificates
4. **List certificates** - Show all generated certificates
5. **Configure credentials** - Set up Cloudflare authentication
6. **Create renewal task** - Set up automatic renewal (Windows)
7. **Staging mode** - Toggle test mode
8. **Convert to PFX** - Convert PEM to PFX format
9. **Exit**

#### Usage Examples

##### Single Domain
```
Enter domains: example.com
```

##### Multiple Domains
```
Enter domains: example.com, www.example.com, api.example.com
```

##### Wildcard Certificate
```
Enter domains: *.example.com, example.com
```

### 🔑 API Token vs Global API Key

#### Option 1: API Token (Recommended) ✅

More secure with limited permissions.

##### Creating an API Token:

1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)
2. Click **"Create Token"**
3. Use template **"Edit zone DNS"** or create custom with:
   - **Permissions:**
     - `Zone → DNS → Edit`
     - `Zone → Zone → Read`
   - **Zone Resources:**
     - `Include → Specific zone → your-domain.com`
4. Click **"Continue to summary"**
5. Click **"Create Token"**
6. Copy the generated token

##### Configuration:
```json
{
  "cloudflare_api_token": "Vx7bwah6WqyQPseu3A_eTu9u8XbmKvJvp2H3yjR4",
  "cloudflare_email": "",
  "cloudflare_api_key": ""
}
```

#### Option 2: Global API Key ⚠️

Less secure with full account access.

##### Getting Global API Key:

1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)
2. Under **"API Keys"**, find **"Global API Key"**
3. Click **"View"**
4. Enter your password
5. Copy the key

##### Configuration:
```json
{
  "cloudflare_api_token": "",
  "cloudflare_email": "your-email@example.com",
  "cloudflare_api_key": "c2547eb745079dac9320b638f5e225cf483cc5cfdda41"
}
```

### 📁 File Formats

#### Generated Files

The script generates the following files in the certificate directory:

```
certificate_path/
├── config/
│   └── live/
│       └── example.com/
│           ├── cert.pem          # Certificate only
│           ├── privkey.pem       # Private key
│           ├── fullchain.pem     # Certificate + intermediates
│           ├── chain.pem         # Intermediate certificates
│           └── example.com.pfx   # PKCS12 format (if converted)
├── work/                         # Certbot working directory
└── logs/                         # Certbot logs
```

#### Format Usage

| File | Format | Used By |
|------|--------|---------|
| `cert.pem` + `privkey.pem` | PEM | Nginx, Apache, most web servers |
| `fullchain.pem` + `privkey.pem` | PEM | Nginx (recommended) |
| `example.com.pfx` | PKCS12/PFX | IIS, Windows, Tomcat, Exchange |

### 🔄 Automation

#### Windows Task Scheduler

Create an automatic renewal task:

```bash
# Using the script menu
python gerar_ssl.py
# Choose option 6

# Or manually with PowerShell
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument '"C:\path\to\gerar_ssl.py" --renew'
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
Register-ScheduledTask -TaskName "SSL_Certificate_Renewal" -Action $action -Trigger $trigger -RunLevel Highest
```

#### Linux Cron

Add to crontab for automatic renewal:

```bash
# Edit crontab
crontab -e

# Add daily renewal check at 3 AM
0 3 * * * /usr/bin/python3 /path/to/gerar_ssl.py --renew >> /var/log/ssl-renewal.log 2>&1
```

### 🔧 Troubleshooting

#### Common Issues

##### 1. Rate Limit Exceeded

**Error:** `Error creating new order :: too many certificates`

**Solution:** 
- Enable staging mode (option 7) for testing
- Wait for rate limit reset (weekly)
- Let's Encrypt limits: 50 certificates/domain/week

##### 2. DNS Propagation Timeout

**Error:** `DNS problem: NXDOMAIN`

**Solution:**
- Increase propagation time in the script
- Check if domain is properly configured in Cloudflare
- Verify DNS records are being created

##### 3. Permission Denied (Linux)

**Error:** `Permission denied: '/etc/certificates'`

**Solution:**
```bash
sudo python3 gerar_ssl.py
# Or change certificate_path to user directory
```

##### 4. PFX Conversion Failed

**Error:** `OpenSSL not found`

**Solution:**
```bash
# Windows
winget install OpenSSL.OpenSSL

# Linux
sudo apt install openssl

# The script will use Python cryptography as fallback
```

### 🔒 Security Best Practices

1. **Use API Tokens** instead of Global API Keys
2. **Restrict API Token permissions** to specific zones
3. **Protect configuration file**:
   ```bash
   # Linux/macOS
   chmod 600 ssl-config.json
   
   # Windows (PowerShell as Admin)
   icacls ssl-config.json /inheritance:r /grant:r "$env:USERNAME:(R)"
   ```
4. **Use strong PFX passwords** for production
5. **Enable staging mode** for testing
6. **Regular certificate renewal** (automated)
7. **Monitor expiration dates**
8. **Backup certificates** and keys securely

---

## 🤝 Contribuindo / Contributing

Contribuições são bem-vindas! Por favor, sinta-se à vontade para enviar um Pull Request.

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 Licença / License

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Agradecimentos / Acknowledgments

- [Let's Encrypt](https://letsencrypt.org/) - Certificados SSL gratuitos / Free SSL certificates
- [Cloudflare](https://www.cloudflare.com/) - Serviços DNS / DNS services
- [Certbot](https://certbot.eff.org/) by EFF
- [Python Community](https://www.python.org/community/)

## 📞 Suporte / Support

- **Issues:** [GitHub Issues](https://github.com/elvisfalmeida/ssl-certificate-generator/issues)
- **Discussions:** [GitHub Discussions](https://github.com/elvisfalmeida/ssl-certificate-generator/discussions)

---

**⭐ Se este projeto ajudou você, considere dar uma estrela!**  
**⭐ If this project helped you, please consider giving it a star!**

---

Desenvolvido com ❤️ por [Elvis F. Almeida](https://github.com/elvisfalmeida)
