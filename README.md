# ChamaObra — Landing pages para clientes e prestadores

Landing page baseada na estrutura da página Payflow Homepage 02 enviada como referência. Foram mantidas as seções, a hierarquia visual e as imagens originais do template; textos, marca, navegação e cores foram adaptados para o ChamaObra.

## Como executar

1. Extraia o ZIP.
2. Rode um servidor local na pasta:

```bash
python3 -m http.server 5500 --bind 127.0.0.1
```

3. Acesse `http://localhost:5500/clientes/` ou `http://localhost:5500/prestadores/`. A raiz abre a página de clientes.

A folha de estilos original do template, suas imagens e os scripts Webflow são carregados dos servidores externos originais. Portanto, é necessário estar conectado à internet para que a página mantenha a aparência e as animações do template.

## Lista de espera

Os formulários enviam ao Web3Forms e mostram a confirmação após o serviço aceitar o envio. O endereço de destino é definido pela Access Key do formulário no painel do Web3Forms. O perfil e a opção selecionada são incluídos no cadastro.

## Arquivos

- `clientes/index.html` e `prestadores/index.html`: conteúdo de cada página.
- `index.html`: entrada para a página de clientes.
- `styles.css`: cores ChamaObra e ajustes responsivos.
- `assets/logo-chamaobra.webp`: logo enviada, recortada para uso no cabeçalho e rodapé.

## Hospedagem na Vercel

Importe a pasta que contém o `vercel.json` como a raiz do projeto. A configuração serve o HTML, CSS e JavaScript diretamente, sem etapa de build ou servidor Python. As páginas ficam em `/clientes/` e `/prestadores/`. A raiz redireciona para clientes.

O formulário usa o Web3Forms diretamente no navegador. Após publicar, teste um cadastro em cada página no domínio da Vercel. Se houver restrição de domínio no painel do Web3Forms, inclua o domínio usado na publicação.
