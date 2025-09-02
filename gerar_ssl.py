#!/usr/bin/env python3
"""
Script para gerar certificados SSL usando Let's Encrypt com validação DNS via Cloudflare
Autor: Elvis F. Almeida
GitHub: https://github.com/elvisfalmeida
Requisitos: Python 3.7+ e pip
"""

import os
import sys
import json
import time
import subprocess
import platform
from pathlib import Path
from typing import Dict, List, Optional
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CloudflareSSLManager:
    """Gerenciador de certificados SSL com Cloudflare DNS"""
    
    def __init__(self, config_file: str = "ssl-config.json"):
        """Inicializa o gerenciador com as configurações"""
        self.config_file = config_file
        self.config = self.load_config()
        self.certbot_path = None
        
    def load_config(self) -> Dict:
        """Carrega configurações do arquivo JSON"""
        default_config = {
            "cloudflare_email": "",
            "cloudflare_api_key": "",
            "cloudflare_api_token": "",  # Alternativa ao api_key
            "certificate_path": "C:\\Certificates" if platform.system() == "Windows" else "/etc/certificates",
            "contact_email": "admin@example.com",
            "key_size": 2048,
            "staging": False  # Use True para testes
        }
        
        if os.path.exists(self.config_file):
            logger.info(f"Carregando configuração de {self.config_file}")
            with open(self.config_file, 'r') as f:
                loaded_config = json.load(f)
                default_config.update(loaded_config)
        else:
            logger.warning(f"Arquivo de configuração não encontrado. Criando {self.config_file}")
            self.save_config(default_config)
            
        return default_config
    
    def save_config(self, config: Dict):
        """Salva configurações no arquivo JSON"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
        logger.info(f"Configuração salva em {self.config_file}")
    
    def install_dependencies(self):
        """Instala as dependências necessárias"""
        logger.info("Verificando e instalando dependências...")
        
        # Lista de pacotes necessários
        packages = [
            "certbot",
            "certbot-dns-cloudflare",
            "cloudflare"
        ]
        
        for package in packages:
            try:
                __import__(package.replace('-', '_'))
                logger.info(f"✓ {package} já instalado")
            except ImportError:
                logger.info(f"Instalando {package}...")
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install", package, "--quiet"
                ])
                logger.info(f"✓ {package} instalado com sucesso")
    
    def create_cloudflare_ini(self) -> str:
        """Cria arquivo INI com credenciais da Cloudflare"""
        ini_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloudflare.ini")
        
        # Determinar qual credencial usar
        if self.config.get("cloudflare_api_token"):
            ini_content = f"dns_cloudflare_api_token = {self.config['cloudflare_api_token']}\n"
        else:
            ini_content = f"""dns_cloudflare_email = {self.config['cloudflare_email']}
dns_cloudflare_api_key = {self.config['cloudflare_api_key']}
"""
        
        with open(ini_path, 'w') as f:
            f.write(ini_content)
        
        # Proteger o arquivo (no Windows, isso é limitado)
        if platform.system() != "Windows":
            os.chmod(ini_path, 0o600)
        
        logger.info(f"Arquivo de credenciais criado: {ini_path}")
        return ini_path
    
    def convert_to_pfx(self, domain: str, password: str = "123456"):
        """Converte certificado PEM para PFX/P12"""
        cert_dir = Path(self.config['certificate_path']) / "config" / "live" / domain
        
        if not cert_dir.exists():
            logger.error(f"Certificado não encontrado para {domain}")
            return False
        
        cert_file = cert_dir / "cert.pem"
        key_file = cert_dir / "privkey.pem"
        chain_file = cert_dir / "chain.pem"
        pfx_file = cert_dir / f"{domain}.pfx"
        
        try:
            # Tentar usar OpenSSL do sistema
            cmd = [
                "openssl", "pkcs12", "-export",
                "-out", str(pfx_file),
                "-inkey", str(key_file),
                "-in", str(cert_file),
                "-certfile", str(chain_file),
                "-passout", f"pass:{password}"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✓ Arquivo PFX criado: {pfx_file}")
                logger.info(f"  Senha: {password}")
                return True
            else:
                # Se OpenSSL não estiver disponível, usar método Python
                logger.info("OpenSSL não encontrado, usando método Python...")
                return self.convert_to_pfx_python(domain, password)
                
        except FileNotFoundError:
            # OpenSSL não está instalado, usar método Python
            return self.convert_to_pfx_python(domain, password)
    
    def convert_to_pfx_python(self, domain: str, password: str = "123456"):
        """Converte PEM para PFX usando Python puro"""
        try:
            from cryptography import x509
            from cryptography.hazmat.backends import default_backend
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.serialization import pkcs12
            
        except ImportError:
            logger.info("Instalando biblioteca cryptography...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
            from cryptography import x509
            from cryptography.hazmat.backends import default_backend
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.serialization import pkcs12
        
        cert_dir = Path(self.config['certificate_path']) / "config" / "live" / domain
        
        # Ler arquivos
        with open(cert_dir / "cert.pem", "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read(), default_backend())
        
        with open(cert_dir / "privkey.pem", "rb") as f:
            key = serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())
        
        # Ler certificados da cadeia
        cas = []
        with open(cert_dir / "chain.pem", "rb") as f:
            chain_data = f.read()
            # Dividir múltiplos certificados
            for cert_pem in chain_data.split(b'-----END CERTIFICATE-----'):
                if b'-----BEGIN CERTIFICATE-----' in cert_pem:
                    cert_pem += b'-----END CERTIFICATE-----'
                    cas.append(x509.load_pem_x509_certificate(cert_pem, default_backend()))
        
        # Criar PFX
        pfx_data = pkcs12.serialize_key_and_certificates(
            name=domain.encode(),
            key=key,
            cert=cert,
            cas=cas if cas else None,
            encryption_algorithm=serialization.BestAvailableEncryption(password.encode())
        )
        
        pfx_file = cert_dir / f"{domain}.pfx"
        with open(pfx_file, "wb") as f:
            f.write(pfx_data)
        
        logger.info(f"✓ Arquivo PFX criado: {pfx_file}")
        logger.info(f"  Senha: {password}")
        return True
    
    def generate_certificate(self, domains: List[str], force_renewal: bool = False):
        """Gera certificado para os domínios especificados"""
        if not domains:
            raise ValueError("Nenhum domínio especificado")
        
        # Criar diretório de certificados se não existir
        cert_path = Path(self.config['certificate_path'])
        cert_path.mkdir(parents=True, exist_ok=True)
        
        # Criar arquivo de credenciais
        ini_file = self.create_cloudflare_ini()
        
        try:
            # Montar comando certbot
            cmd = [
                "certbot", "certonly",
                "--dns-cloudflare",
                "--dns-cloudflare-credentials", ini_file,
                "--dns-cloudflare-propagation-seconds", "30",
                "--agree-tos",
                "--non-interactive",
                "--expand",
                "--email", self.config['contact_email'],
                "--cert-path", str(cert_path),
                "--key-path", str(cert_path),
                "--fullchain-path", str(cert_path),
                "--chain-path", str(cert_path),
                "--work-dir", str(cert_path / "work"),
                "--config-dir", str(cert_path / "config"),
                "--logs-dir", str(cert_path / "logs"),
            ]
            
            # Adicionar flag de staging se configurado
            if self.config.get('staging'):
                cmd.append("--staging")
                logger.warning("MODO STAGING ATIVO - Certificados serão de teste!")
            
            # Adicionar domínios
            for domain in domains:
                cmd.extend(["-d", domain.strip()])
            
            # Adicionar força renovação se necessário
            if force_renewal:
                cmd.append("--force-renewal")
            
            # Log do comando (sem credenciais)
            logger.info(f"Gerando certificado para: {', '.join(domains)}")
            logger.debug(f"Comando: {' '.join(cmd[:10])}...")  # Log parcial sem credenciais
            
            # Executar certbot
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False
            )
            
            if result.returncode == 0:
                logger.info("✓ Certificado gerado com sucesso!")
                self.show_certificate_info(domains[0])
                
                # Perguntar se quer gerar PFX
                criar_pfx = input("\nDeseja criar arquivo PFX para IIS/Windows? (S/N): ").strip().upper()
                if criar_pfx == 'S':
                    senha = input("Digite a senha para o PFX (1-6 para senha simples, ou digite outra): ").strip()
                    if senha in ['1', '2', '3', '4', '5', '6']:
                        senha = '123456'
                        logger.info("Usando senha padrão: 123456")
                    self.convert_to_pfx(domains[0], senha)
                
                return True
            else:
                logger.error(f"Erro ao gerar certificado: {result.stderr}")
                if "rate limit" in result.stderr.lower():
                    logger.error("LIMITE DE TAXA ATINGIDO! Let's Encrypt tem limites:")
                    logger.error("- 50 certificados por domínio por semana")
                    logger.error("- 5 certificados duplicados por semana")
                    logger.error("Use --staging para testes!")
                return False
                
        finally:
            # Limpar arquivo de credenciais
            if os.path.exists(ini_file):
                os.remove(ini_file)
                logger.debug("Arquivo de credenciais removido")
    
    def show_certificate_info(self, domain: str):
        """Mostra informações sobre o certificado gerado"""
        cert_dir = Path(self.config['certificate_path']) / "config" / "live" / domain
        
        if cert_dir.exists():
            logger.info("\n" + "="*50)
            logger.info("CERTIFICADO GERADO COM SUCESSO!")
            logger.info("="*50)
            logger.info(f"Arquivos salvos em: {cert_dir}")
            logger.info(f"  • Certificado: {cert_dir / 'cert.pem'}")
            logger.info(f"  • Chave Privada: {cert_dir / 'privkey.pem'}")
            logger.info(f"  • Cadeia Completa: {cert_dir / 'fullchain.pem'}")
            logger.info(f"  • Cadeia: {cert_dir / 'chain.pem'}")
            logger.info("="*50)
    
    def renew_certificates(self):
        """Renova todos os certificados que precisam"""
        logger.info("Verificando certificados para renovação...")
        
        cmd = [
            "certbot", "renew",
            "--dns-cloudflare",
            "--dns-cloudflare-credentials", self.create_cloudflare_ini(),
            "--config-dir", str(Path(self.config['certificate_path']) / "config"),
            "--work-dir", str(Path(self.config['certificate_path']) / "work"),
            "--logs-dir", str(Path(self.config['certificate_path']) / "logs"),
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("✓ Renovação concluída com sucesso!")
            logger.info(result.stdout)
        else:
            logger.error(f"Erro na renovação: {result.stderr}")
    
    def list_certificates(self):
        """Lista todos os certificados instalados"""
        logger.info("\nCertificados instalados:")
        logger.info("-" * 50)
        
        config_dir = Path(self.config['certificate_path']) / "config" / "live"
        
        if not config_dir.exists():
            logger.info("Nenhum certificado encontrado.")
            return
        
        for cert_dir in config_dir.iterdir():
            if cert_dir.is_dir():
                cert_file = cert_dir / "cert.pem"
                if cert_file.exists():
                    logger.info(f"\n• Domínio: {cert_dir.name}")
                    logger.info(f"  Caminho: {cert_dir}")
                    
                    # Tentar obter informações do certificado
                    try:
                        result = subprocess.run(
                            ["certbot", "certificates", 
                             "--config-dir", str(Path(self.config['certificate_path']) / "config")],
                            capture_output=True,
                            text=True
                        )
                        if cert_dir.name in result.stdout:
                            # Extrair informações relevantes
                            for line in result.stdout.split('\n'):
                                if 'Expiry Date:' in line or 'Domains:' in line:
                                    logger.info(f"  {line.strip()}")
                    except:
                        pass

def create_windows_task():
    """Cria tarefa agendada no Windows para renovação automática"""
    logger.info("\nCriando tarefa agendada para renovação automática...")
    
    script_path = os.path.abspath(__file__)
    python_path = sys.executable
    
    # Comando PowerShell para criar tarefa
    ps_script = f"""
    $action = New-ScheduledTaskAction -Execute "{python_path}" -Argument '"{script_path}" --renew'
    $trigger = New-ScheduledTaskTrigger -Daily -At 3am
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
    
    Register-ScheduledTask -TaskName "RenovarCertificadosSSL_Python" `
        -Action $action -Trigger $trigger -Settings $settings `
        -Description "Renovação automática de certificados SSL via Cloudflare" `
        -RunLevel Highest
    """
    
    result = subprocess.run(
        ["powershell", "-Command", ps_script],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        logger.info("✓ Tarefa agendada criada com sucesso!")
    else:
        logger.error(f"Erro ao criar tarefa: {result.stderr}")

def main():
    """Função principal"""
    print("\n" + "="*50)
    print("   GERADOR DE CERTIFICADOS SSL")
    print("   Cloudflare DNS + Let's Encrypt")
    print("="*50)
    
    manager = CloudflareSSLManager()
    
    # Verificar argumentos de linha de comando
    if len(sys.argv) > 1:
        if sys.argv[1] == "--renew":
            manager.renew_certificates()
            return
        elif sys.argv[1] == "--install":
            manager.install_dependencies()
            return
    
    while True:
        print("\n1. Instalar dependências")
        print("2. Gerar novo certificado")
        print("3. Renovar certificados")
        print("4. Listar certificados")
        print("5. Configurar credenciais")
        print("6. Criar tarefa de renovação automática (Windows)")
        print("7. Modo Staging (teste)")
        print("8. Converter certificado para PFX")
        print("9. Sair")
        
        choice = input("\nEscolha uma opção: ").strip()
        
        if choice == "1":
            manager.install_dependencies()
            
        elif choice == "2":
            domains_input = input("\nDigite os domínios (separados por vírgula): ").strip()
            if domains_input:
                domains = [d.strip() for d in domains_input.split(",")]
                manager.generate_certificate(domains)
            
        elif choice == "3":
            manager.renew_certificates()
            
        elif choice == "4":
            manager.list_certificates()
            
        elif choice == "5":
            print("\nConfigurando credenciais da Cloudflare...")
            print("\nEscolha o método de autenticação:")
            print("1. API Token (Recomendado - mais seguro)")
            print("2. Global API Key (precisa do email)")
            
            auth_choice = input("\nEscolha (1 ou 2): ").strip()
            
            if auth_choice == "1":
                print("\n📌 Como criar um API Token:")
                print("1. Acesse: https://dash.cloudflare.com/profile/api-tokens")
                print("2. Clique em 'Create Token'")
                print("3. Use o template 'Edit zone DNS' ou crie com:")
                print("   - Zone → DNS → Edit")
                print("   - Zone → Zone → Read")
                print("   - Zone Resources → Include → Specific zone → example.com")
                print("4. Copie o token gerado\n")
                
                manager.config['cloudflare_api_token'] = input("Cole o API Token aqui: ").strip()
                manager.config['cloudflare_api_key'] = ""
                manager.config['cloudflare_email'] = ""
                print("✓ Usando API Token (não precisa de Zone ID ou email)")
            else:
                print("\n📌 Como obter a Global API Key:")
                print("1. Acesse: https://dash.cloudflare.com/profile/api-tokens")
                print("2. Em 'API Keys', veja 'Global API Key'")
                print("3. Clique em 'View' e copie\n")
                
                manager.config['cloudflare_email'] = input("Email da sua conta Cloudflare: ").strip()
                manager.config['cloudflare_api_key'] = input("Global API Key: ").strip()
                manager.config['cloudflare_api_token'] = ""
                print("✓ Usando Global API Key")
            
            manager.config['contact_email'] = input("\nEmail para notificações do Let's Encrypt: ").strip()
            
            cert_path = input(f"Diretório para certificados [{manager.config['certificate_path']}]: ").strip()
            if cert_path:
                manager.config['certificate_path'] = cert_path
            
            manager.save_config(manager.config)
            print("\n✅ Configuração salva com sucesso!")
            print("ℹ️  O Cloudflare detecta automaticamente o Zone ID")
            
        elif choice == "6":
            create_windows_task()
            
        elif choice == "7":
            manager.config['staging'] = not manager.config.get('staging', False)
            status = "ATIVADO" if manager.config['staging'] else "DESATIVADO"
            logger.info(f"Modo Staging {status}")
            manager.save_config(manager.config)
            
        elif choice == "8":
            # Converter para PFX
            print("\nCertificados disponíveis:")
            config_dir = Path(manager.config['certificate_path']) / "config" / "live"
            if config_dir.exists():
                domains = [d.name for d in config_dir.iterdir() if d.is_dir()]
                for i, domain in enumerate(domains, 1):
                    print(f"{i}. {domain}")
                
                if domains:
                    escolha = input("\nEscolha o número do domínio: ").strip()
                    try:
                        idx = int(escolha) - 1
                        if 0 <= idx < len(domains):
                            senha = input("Digite a senha para o PFX (1-6 para senha simples): ").strip()
                            if senha in ['1', '2', '3', '4', '5', '6']:
                                senha = '123456'
                                print("Usando senha padrão: 123456")
                            manager.convert_to_pfx(domains[idx], senha)
                        else:
                            print("Opção inválida!")
                    except ValueError:
                        print("Digite um número válido!")
                else:
                    print("Nenhum certificado encontrado!")
            else:
                print("Nenhum certificado encontrado!")
            
        elif choice == "9":
            print("\nSaindo...")
            break
        else:
            print("\nOpção inválida!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário.")
    except Exception as e:
        logger.error(f"Erro: {e}")
        input("\nPressione Enter para sair...")
