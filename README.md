# Portal Saúde & Bem-Estar

Versão atualizada conforme a Atividade Prática: Portal Saúde & Bem-Estar. A aplicação é um monólito Flask com templates Jinja2, autenticação por sessão assinada, cálculo de indicadores corporais, metas e evolução fotográfica.

## Funcionalidades

- Calculadora pública de IMC e percentual de gordura pela fórmula de Deurenberg;
- Cadastro e login com hash `pbkdf2:sha256`, botão de visualizar senha e alerta de Caps Lock;
- Dashboard protegido com registro de medição e foto corporal obrigatória;
- Upload organizado em `static/uploads/evolucao/<user_id>/<historico_id>.<ext>`;
- Gráfico interativo com Chart.js e linha do tempo fotográfica;
- Coleções `usuarios`, `historico_medidas` e `metas` no Firestore;
- Fallback local em `data/collections.json` para desenvolvimento sem credenciais;
- Perfil com atualização de dados, redefinição de senha e soft delete;
- Painel administrativo com indicadores e ativação/desativação de usuários;
- Rota `/math` removida conforme o enunciado.

## Estrutura

```text
config/settings.py       Configuração e variáveis de ambiente
services/                Persistência, autenticação e regras de saúde
routes/                  Blueprints públicos, auth, usuário e admin
utils/security.py        CSRF, decoradores e upload de imagens
templates/               Templates Jinja2 com herança de base.html
static/                  CSS, JavaScript, logo e uploads
app.py                   Fábrica e entrada da aplicação
Procfile                 Comando para Render
vercel.json              Configuração alternativa para Vercel
```

## Execução local

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp env.example .env
flask --app app run --debug
```

Sem `FIREBASE_CREDENTIALS_JSON`, o projeto usa o fallback local. Na primeira execução é criado o administrador padrão `admin@portal.com` com senha `admin123`; defina `ADMIN_EMAIL` e `ADMIN_PASSWORD` no ambiente para substituir esses valores.

## Deploy

No Render, use o `Procfile` incluído e cadastre `SECRET_KEY` e `FIREBASE_CREDENTIALS_JSON`. O JSON das credenciais é lido com `json.loads()` e utilizado para inicializar o Firebase Admin SDK. Em hospedagem gratuita, o disco é efêmero; por isso o Firestore guarda os dados estruturados e a interface possui fallback visual para imagens ausentes.
