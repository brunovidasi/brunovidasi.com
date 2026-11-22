#!/usr/bin/env python3
"""Build resume.pdf, curriculo.pdf and resume_es.pdf from the data below.

Usage: python3 scripts/resume/build.py
Renders an HTML page per language and prints it to PDF with headless Chrome.
"""
import html
import os
import subprocess
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHROME = os.environ.get(
    "CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
)

CONTACT_1 = "Sydney, {country}   |   +61 473 216 970   |   brunovidasi@gmail.com"
CONTACT_2 = "brunovidasi.com   |   linkedin.com/in/brunovidasi   |   github.com/brunovidasi"

EN = {
    "file": "resume.pdf",
    "lang": "en",
    "country": "Australia",
    "headline": "Senior Software Developer — Full-Stack, Front-End & E-commerce",
    "h_summary": "Professional Summary",
    "summary": [
        "Senior Software Developer with 14+ years of experience across full-stack, front-end, and e-commerce "
        "development. Delivered solutions for enterprise clients including Afterpay, American Express, Lego, and "
        "AstraZeneca. Strong track record in technical leadership, mentoring, and process improvement.",
        "Australian citizen based in Sydney; fluent in English, Portuguese, and Spanish.",
    ],
    "h_skills": "Core Skills",
    "skills": [
        ("Languages & Front-End", "JavaScript (ES6+), TypeScript, React, Next.js, jQuery, HTML5, CSS3, Tailwind CSS"),
        ("Back-End & Frameworks", "PHP, Node.js, Laravel, CodeIgniter"),
        ("E-commerce Platforms", "Shopify (Liquid), Salesforce Commerce Cloud, SAP Hybris"),
        ("CMS", "Contentful (headless CMS), Drupal 7, Drupal 8"),
        ("Email / eDM Development", "HTML email production, Outlook/MSO rendering, cross-client QA"),
        ("Data & Integration", "MySQL, RESTful APIs, GraphQL, systems integration"),
        ("Tools & Collaboration", "Git, Jira, Confluence, Bitbucket"),
        ("Practices", "Agile/Scrum, full SDLC, code review, A/B testing, technical documentation"),
        ("Leadership", "Technical leadership, mentoring, stakeholder communication"),
    ],
    "h_experience": "Professional Experience",
    "jobs": [
        {
            "title": "Software Engineer (Contract)",
            "where": "Dijitally, Sydney (Remote)",
            "when": "Sep 2026 – Present",
            "clients": "Main client: Afterpay",
            "bullets": [
                "Build the new Afterpay for Business website as a freelance contract engineer, as part of a wider digital transformation and replatforming initiative.",
                "Develop the front end with Next.js, React, TypeScript, and Tailwind CSS, integrated with a Contentful headless CMS via REST and GraphQL APIs.",
                "Design scalable, reusable content models and component-driven page templates, so marketing teams can build and update pages independently.",
                "Write content-type creation and migration scripts with the Contentful CMA/CDA SDKs to automate environment setup and move legacy content into the new platform.",
                "Optimise content delivery performance and support multi-locale content; contribute to CI/CD workflows for content and code deployment.",
                "Collaborate remotely with designers, content strategists, and engineers on Australian (AEST) hours.",
            ],
        },
        {
            "title": "Senior Developer",
            "where": "Dentsu, Sydney",
            "when": "Aug 2023 – Aug 2026",
            "clients": "Main client: American Express",
            "bullets": [
                "Provided technical guidance across the full SDLC — requirements, design, development, testing, and documentation — for a major enterprise client.",
                "Owned end-to-end delivery of complex application features, working independently with full ownership of technical decisions.",
                "Maintained long-term code reusability and platform stability; integrated new technologies into existing systems.",
                "Mentored engineers and led internal knowledge-sharing sessions.",
                "Delivered HTML email (eDM) production for enterprise campaigns, coding for Outlook/MSO rendering and cross-client compatibility.",
                "Built internal HTML/JS/CSS tools (validators, minifiers, diff utilities) to streamline QA workflows.",
            ],
        },
        {
            "title": "Technical Lead / Front-End Developer",
            "where": "General Pants Co, Sydney",
            "when": "Oct 2022 – Jul 2023",
            "clients": "Clients: Alquemie Group, SurfStitch, Ginger & Smart, Lego, AlphabetSoup, Insight",
            "bullets": [
                "Led front-end development across Shopify, SAP Hybris, and Salesforce Commerce Cloud storefronts using HTML5, CSS3, jQuery, and React.",
                "Managed a conversion-optimisation programme, including A/B test implementation.",
                "Delivered RESTful API integrations within an agile team spanning internal and external members.",
                "Managed team workload, workflow, and delivery accountability.",
            ],
        },
        {
            "title": "Software Programmer",
            "where": "The Hallway, Sydney",
            "when": "Oct 2017 – Oct 2022 (5 years)",
            "clients": "Clients: Rheem Hot Water, Western Sydney Airport, Westconnex, AstraZeneca",
            "bullets": [
                "Elicited, analysed, and documented software requirements across multiple enterprise clients; produced development effort estimates.",
                "Built applications, software frameworks, and websites using PHP, Drupal 7, Drupal 8, and Node.js on the back end, with JavaScript, HTML5, and CSS3 on the front end.",
                "Delivered integrations between information systems for clients spanning utilities, infrastructure, and pharmaceuticals.",
                "Assisted with web-based software maintenance, testing, and debugging across a long-running, multi-year client portfolio.",
                "Authored technical software documentation to support ongoing maintenance and handovers.",
            ],
        },
        {
            "title": "Software Programmer",
            "where": "SCE, Rio de Janeiro",
            "when": "Jun 2015 – Feb 2017",
            "bullets": [
                "Elicited and documented e-commerce software requirements; estimated development effort.",
                "Developed e-commerce applications using PHP, OpenCart, Laravel, and CodeIgniter, with MySQL database design and API integrations.",
            ],
        },
        {
            "title": "Junior Software Programmer",
            "where": "AM4, Rio de Janeiro",
            "when": "Aug 2014 – May 2015",
            "bullets": [
                "Developed applications and websites using PHP and ASP.NET on the back end, with JavaScript, HTML5, and CSS3 on the front end.",
                "Designed and implemented MySQL databases; built and integrated web-service APIs.",
                "Assisted with software maintenance, testing, and debugging; authored technical documentation.",
            ],
        },
        {
            "title": "Software Development Intern",
            "where": "Imaginatto, Rio de Janeiro",
            "when": "Jul 2013 – Jun 2014",
            "bullets": [
                "Built web-based applications and MySQL databases using PHP, CakePHP, and CodeIgniter, with JavaScript, HTML5, and CSS3 on the front end.",
                "Participated in the full software development lifecycle — requirements, design, estimation, implementation, testing, and debugging.",
                "Assisted with maintenance of web-based and Android applications.",
            ],
        },
    ],
    "h_education": "Education",
    "education": [
        "Bachelor of Information Systems — Estácio de Sá University, Rio de Janeiro (2012 – 2016)",
        "Certificate IV in Project Management — Australian Pacific College, Sydney (2018)",
    ],
    "h_languages": "Languages",
    "languages": "English — Full professional proficiency   |   Portuguese — Native   |   Spanish — Full professional proficiency",
}

PT = {
    "file": "curriculo.pdf",
    "lang": "pt-BR",
    "country": "Austrália",
    "headline": "Desenvolvedor de Software Sênior — Full-Stack, Front-End & E-commerce",
    "h_summary": "Resumo Profissional",
    "summary": [
        "Desenvolvedor de Software Sênior com mais de 14 anos de experiência em desenvolvimento full-stack, "
        "front-end e e-commerce. Entregou soluções para clientes corporativos como Afterpay, American Express, Lego e "
        "AstraZeneca. Sólido histórico em liderança técnica, mentoria e melhoria de processos.",
        "Cidadão australiano baseado em Sydney; fluente em inglês, português e espanhol.",
    ],
    "h_skills": "Principais Habilidades",
    "skills": [
        ("Linguagens & Front-End", "JavaScript (ES6+), TypeScript, React, Next.js, jQuery, HTML5, CSS3, Tailwind CSS"),
        ("Back-End & Frameworks", "PHP, Node.js, Laravel, CodeIgniter"),
        ("Plataformas de E-commerce", "Shopify (Liquid), Salesforce Commerce Cloud, SAP Hybris"),
        ("CMS", "Contentful (CMS headless), Drupal 7, Drupal 8"),
        ("Desenvolvimento de E-mail / eDM", "Produção de e-mails em HTML, renderização Outlook/MSO, QA multi-cliente"),
        ("Dados & Integração", "MySQL, APIs RESTful, GraphQL, integração de sistemas"),
        ("Ferramentas & Colaboração", "Git, Jira, Confluence, Bitbucket"),
        ("Práticas", "Agile/Scrum, ciclo completo de SDLC, revisão de código, testes A/B, documentação técnica"),
        ("Liderança", "Liderança técnica, mentoria, comunicação com stakeholders"),
    ],
    "h_experience": "Experiência Profissional",
    "jobs": [
        {
            "title": "Engenheiro de Software (Contrato)",
            "where": "Dijitally, Sydney (Remoto)",
            "when": "Set 2026 – Presente",
            "clients": "Principal cliente: Afterpay",
            "bullets": [
                "Desenvolve o novo website Afterpay for Business como engenheiro freelancer contratado, parte de uma iniciativa mais ampla de transformação digital e replataformização.",
                "Desenvolve o front-end com Next.js, React, TypeScript e Tailwind CSS, integrado a um CMS headless Contentful via APIs REST e GraphQL.",
                "Projeta modelos de conteúdo escaláveis e reutilizáveis e templates de página baseados em componentes, permitindo que as equipes de marketing criem e atualizem páginas de forma independente.",
                "Escreve scripts de criação de content types e de migração com os SDKs CMA/CDA do Contentful para automatizar a configuração de ambientes e migrar conteúdo legado para a nova plataforma.",
                "Otimiza a performance de entrega de conteúdo e oferece suporte a conteúdo multi-idioma; contribui para os fluxos de CI/CD de deploy de conteúdo e código.",
                "Colabora remotamente com designers, estrategistas de conteúdo e engenheiros no fuso horário australiano (AEST).",
            ],
        },
        {
            "title": "Desenvolvedor Sênior",
            "where": "Dentsu, Sydney",
            "when": "Ago 2023 – Ago 2026",
            "clients": "Principal cliente: American Express",
            "bullets": [
                "Forneceu orientação técnica em todo o ciclo de SDLC — requisitos, design, desenvolvimento, testes e documentação — para um grande cliente corporativo.",
                "Responsável pela entrega ponta a ponta de funcionalidades complexas de aplicações, trabalhando de forma independente com total autonomia sobre as decisões técnicas.",
                "Manteve a reutilização de código a longo prazo e a estabilidade da plataforma; integrou novas tecnologias aos sistemas existentes.",
                "Orientou engenheiros e liderou sessões internas de compartilhamento de conhecimento.",
                "Realizou a produção de e-mails em HTML (eDM) para campanhas corporativas, codificando para renderização no Outlook/MSO e compatibilidade entre clientes de e-mail.",
                "Desenvolveu ferramentas internas em HTML/JS/CSS (validadores, minificadores, utilitários de comparação) para otimizar os fluxos de QA.",
            ],
        },
        {
            "title": "Líder Técnico / Desenvolvedor Front-End",
            "where": "General Pants Co, Sydney",
            "when": "Out 2022 – Jul 2023",
            "clients": "Clientes: Alquemie Group, SurfStitch, Ginger & Smart, Lego, AlphabetSoup, Insight",
            "bullets": [
                "Liderou o desenvolvimento front-end em lojas Shopify, SAP Hybris e Salesforce Commerce Cloud utilizando HTML5, CSS3, jQuery e React.",
                "Gerenciou um programa de otimização de conversão, incluindo a implementação de testes A/B.",
                "Entregou integrações de APIs RESTful em uma equipe ágil composta por membros internos e externos.",
                "Gerenciou a carga de trabalho, o fluxo de trabalho e a responsabilidade pelas entregas da equipe.",
            ],
        },
        {
            "title": "Programador de Software",
            "where": "The Hallway, Sydney",
            "when": "Out 2017 – Out 2022 (5 anos)",
            "clients": "Clientes: Rheem Hot Water, Western Sydney Airport, Westconnex, AstraZeneca",
            "bullets": [
                "Levantou, analisou e documentou requisitos de software para diversos clientes corporativos; elaborou estimativas de esforço de desenvolvimento.",
                "Desenvolveu aplicações, frameworks de software e websites utilizando PHP, Drupal 7, Drupal 8 e Node.js no back-end, com JavaScript, HTML5 e CSS3 no front-end.",
                "Entregou integrações entre sistemas de informação para clientes dos setores de utilidades, infraestrutura e farmacêutico.",
                "Auxiliou na manutenção, testes e depuração de softwares web em uma carteira de clientes de longa duração, ao longo de vários anos.",
                "Elaborou documentação técnica de software para apoiar a manutenção contínua e transições de equipe.",
            ],
        },
        {
            "title": "Programador de Software",
            "where": "SCE, Rio de Janeiro",
            "when": "Jun 2015 – Fev 2017",
            "bullets": [
                "Levantou e documentou requisitos de software para e-commerce; estimou o esforço de desenvolvimento.",
                "Desenvolveu aplicações de e-commerce utilizando PHP, OpenCart, Laravel e CodeIgniter, com modelagem de banco de dados MySQL e integrações de API.",
            ],
        },
        {
            "title": "Programador de Software Júnior",
            "where": "AM4, Rio de Janeiro",
            "when": "Ago 2014 – Mai 2015",
            "bullets": [
                "Desenvolveu aplicações e websites utilizando PHP e ASP.NET no back-end, com JavaScript, HTML5 e CSS3 no front-end.",
                "Projetou e implementou bancos de dados MySQL; desenvolveu e integrou APIs de web services.",
                "Auxiliou na manutenção, testes e depuração de software; elaborou documentação técnica.",
            ],
        },
        {
            "title": "Estagiário de Desenvolvimento de Software",
            "where": "Imaginatto, Rio de Janeiro",
            "when": "Jul 2013 – Jun 2014",
            "bullets": [
                "Desenvolveu aplicações web e bancos de dados MySQL utilizando PHP, CakePHP e CodeIgniter, com JavaScript, HTML5 e CSS3 no front-end.",
                "Participou de todo o ciclo de desenvolvimento de software — requisitos, design, estimativa, implementação, testes e depuração.",
                "Auxiliou na manutenção de aplicações web e Android.",
            ],
        },
    ],
    "h_education": "Formação Acadêmica",
    "education": [
        "Bacharelado em Sistemas de Informação — Universidade Estácio de Sá, Rio de Janeiro (2012 – 2016)",
        "Certificado IV em Gestão de Projetos — Australian Pacific College, Sydney (2018)",
    ],
    "h_languages": "Idiomas",
    "languages": "Inglês — Proficiência profissional completa   |   Português — Nativo   |   Espanhol — Proficiência profissional completa",
}

ES = {
    "file": "resume_es.pdf",
    "lang": "es",
    "country": "Australia",
    "headline": "Desarrollador de Software Senior — Full-Stack, Front-End y E-commerce",
    "h_summary": "Resumen Profesional",
    "summary": [
        "Desarrollador de Software Senior con más de 14 años de experiencia en desarrollo full-stack, front-end y "
        "e-commerce. Entregó soluciones para clientes corporativos como Afterpay, American Express, Lego y AstraZeneca. "
        "Sólida trayectoria en liderazgo técnico, mentoría y mejora de procesos.",
        "Ciudadano australiano radicado en Sydney; fluido en inglés, portugués y español.",
    ],
    "h_skills": "Habilidades Principales",
    "skills": [
        ("Lenguajes y Front-End", "JavaScript (ES6+), TypeScript, React, Next.js, jQuery, HTML5, CSS3, Tailwind CSS"),
        ("Back-End y Frameworks", "PHP, Node.js, Laravel, CodeIgniter"),
        ("Plataformas de E-commerce", "Shopify (Liquid), Salesforce Commerce Cloud, SAP Hybris"),
        ("CMS", "Contentful (CMS headless), Drupal 7, Drupal 8"),
        ("Desarrollo de Email / eDM", "Producción de correos en HTML, renderización Outlook/MSO, QA multicliente"),
        ("Datos e Integración", "MySQL, APIs RESTful, GraphQL, integración de sistemas"),
        ("Herramientas y Colaboración", "Git, Jira, Confluence, Bitbucket"),
        ("Prácticas", "Agile/Scrum, ciclo completo de SDLC, revisión de código, pruebas A/B, documentación técnica"),
        ("Liderazgo", "Liderazgo técnico, mentoría, comunicación con stakeholders"),
    ],
    "h_experience": "Experiencia Profesional",
    "jobs": [
        {
            "title": "Ingeniero de Software (Contrato)",
            "where": "Dijitally, Sydney (Remoto)",
            "when": "Sep 2026 – Presente",
            "clients": "Principal cliente: Afterpay",
            "bullets": [
                "Desarrolla el nuevo sitio web Afterpay for Business como ingeniero freelance contratado, dentro de una iniciativa más amplia de transformación digital y cambio de plataforma.",
                "Desarrolla el front-end con Next.js, React, TypeScript y Tailwind CSS, integrado con un CMS headless Contentful mediante APIs REST y GraphQL.",
                "Diseña modelos de contenido escalables y reutilizables y plantillas de página basadas en componentes, para que los equipos de marketing creen y actualicen páginas de forma independiente.",
                "Escribe scripts de creación de content types y de migración con los SDKs CMA/CDA de Contentful para automatizar la configuración de entornos y migrar contenido heredado a la nueva plataforma.",
                "Optimiza el rendimiento de entrega de contenido y da soporte a contenido multi-idioma; contribuye a los flujos de CI/CD para el despliegue de contenido y código.",
                "Colabora de forma remota con diseñadores, estrategas de contenido e ingenieros en el horario australiano (AEST).",
            ],
        },
        {
            "title": "Desarrollador Senior",
            "where": "Dentsu, Sydney",
            "when": "Ago 2023 – Ago 2026",
            "clients": "Principal cliente: American Express",
            "bullets": [
                "Brindó orientación técnica en todo el ciclo de SDLC — requisitos, diseño, desarrollo, pruebas y documentación — para un cliente corporativo importante.",
                "Responsable de la entrega integral de funcionalidades complejas de aplicaciones, trabajando de forma independiente con total autonomía sobre las decisiones técnicas.",
                "Mantuvo la reutilización de código a largo plazo y la estabilidad de la plataforma; integró nuevas tecnologías en los sistemas existentes.",
                "Orientó a ingenieros y lideró sesiones internas de intercambio de conocimiento.",
                "Realizó la producción de correos electrónicos en HTML (eDM) para campañas corporativas, codificando para la renderización en Outlook/MSO y la compatibilidad entre distintos clientes de correo.",
                "Desarrolló herramientas internas en HTML/JS/CSS (validadores, minificadores, utilidades de comparación) para optimizar los flujos de trabajo de QA.",
            ],
        },
        {
            "title": "Líder Técnico / Desarrollador Front-End",
            "where": "General Pants Co, Sydney",
            "when": "Oct 2022 – Jul 2023",
            "clients": "Clientes: Alquemie Group, SurfStitch, Ginger & Smart, Lego, AlphabetSoup, Insight",
            "bullets": [
                "Lideró el desarrollo front-end en tiendas Shopify, SAP Hybris y Salesforce Commerce Cloud utilizando HTML5, CSS3, jQuery y React.",
                "Gestionó un programa de optimización de conversión, incluyendo la implementación de pruebas A/B.",
                "Entregó integraciones de APIs RESTful dentro de un equipo ágil compuesto por miembros internos y externos.",
                "Gestionó la carga de trabajo, el flujo de trabajo y la responsabilidad por las entregas del equipo.",
            ],
        },
        {
            "title": "Programador de Software",
            "where": "The Hallway, Sydney",
            "when": "Oct 2017 – Oct 2022 (5 años)",
            "clients": "Clientes: Rheem Hot Water, Western Sydney Airport, Westconnex, AstraZeneca",
            "bullets": [
                "Relevó, analizó y documentó requisitos de software para múltiples clientes corporativos; elaboró estimaciones de esfuerzo de desarrollo.",
                "Desarrolló aplicaciones, frameworks de software y sitios web utilizando PHP, Drupal 7, Drupal 8 y Node.js en el back-end, con JavaScript, HTML5 y CSS3 en el front-end.",
                "Entregó integraciones entre sistemas de información para clientes de los sectores de servicios públicos, infraestructura y farmacéutico.",
                "Colaboró en el mantenimiento, las pruebas y la depuración de software web en una cartera de clientes de larga duración, a lo largo de varios años.",
                "Redactó documentación técnica de software para respaldar el mantenimiento continuo y las transiciones de equipo.",
            ],
        },
        {
            "title": "Programador de Software",
            "where": "SCE, Río de Janeiro",
            "when": "Jun 2015 – Feb 2017",
            "bullets": [
                "Relevó y documentó requisitos de software para e-commerce; estimó el esfuerzo de desarrollo.",
                "Desarrolló aplicaciones de e-commerce utilizando PHP, OpenCart, Laravel y CodeIgniter, con diseño de bases de datos MySQL e integraciones de API.",
            ],
        },
        {
            "title": "Programador de Software Junior",
            "where": "AM4, Río de Janeiro",
            "when": "Ago 2014 – May 2015",
            "bullets": [
                "Desarrolló aplicaciones y sitios web utilizando PHP y ASP.NET en el back-end, con JavaScript, HTML5 y CSS3 en el front-end.",
                "Diseñó e implementó bases de datos MySQL; desarrolló e integró APIs de servicios web.",
                "Colaboró en el mantenimiento, las pruebas y la depuración de software; redactó documentación técnica.",
            ],
        },
        {
            "title": "Pasante de Desarrollo de Software",
            "where": "Imaginatto, Río de Janeiro",
            "when": "Jul 2013 – Jun 2014",
            "bullets": [
                "Desarrolló aplicaciones web y bases de datos MySQL utilizando PHP, CakePHP y CodeIgniter, con JavaScript, HTML5 y CSS3 en el front-end.",
                "Participó en todo el ciclo de vida de desarrollo de software — requisitos, diseño, estimación, implementación, pruebas y depuración.",
                "Colaboró en el mantenimiento de aplicaciones web y Android.",
            ],
        },
    ],
    "h_education": "Formación Académica",
    "education": [
        "Licenciatura en Sistemas de Información — Universidad Estácio de Sá, Río de Janeiro (2012 – 2016)",
        "Certificado IV en Gestión de Proyectos — Australian Pacific College, Sydney (2018)",
    ],
    "h_languages": "Idiomas",
    "languages": "Inglés — Dominio profesional completo   |   Portugués — Nativo   |   Español — Dominio profesional completo",
}

CSS = """
@page { size: A4; margin: 0.7in 0.9in 0.6in 0.9in; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Times New Roman", Times, serif; font-size: 10.6pt; line-height: 1.22; color: #000; }
header { text-align: center; margin-bottom: 14pt; }
h1 { font-size: 20pt; color: #1f3864; margin: 0 0 3pt; letter-spacing: .3pt; }
.headline { font-size: 11pt; color: #6b6b6b; margin-bottom: 4pt; }
.contact { font-size: 9.6pt; white-space: pre; }
h2 { font-size: 12pt; color: #1f3864; text-transform: uppercase; margin: 12pt 0 7pt; padding-bottom: 2pt;
     border-bottom: 1px solid #1f3864; break-after: avoid; }
p { margin: 0 0 7pt; }
.skills div { margin-bottom: 3pt; }
.job { margin-bottom: 6pt; }
.job-head { break-inside: avoid; break-after: avoid; }
.job-title { font-size: 10.8pt; margin-top: 4pt; }
.job-title .sep { white-space: pre; }
.clients { font-style: italic; color: #6b6b6b; font-size: 9.6pt; }
ul { margin: 3pt 0 0; padding-left: 20pt; }
li { margin-bottom: 2pt; padding-left: 4pt; }
li::marker { content: "•  "; }
.langs { white-space: pre-wrap; }
"""


def e(s):
    return html.escape(s, quote=False)


def render(d):
    out = [f'<!doctype html><html lang="{d["lang"]}"><head><meta charset="utf-8"><title>Bruno Vieira</title>',
           f"<style>{CSS}</style></head><body>"]
    out.append("<header><h1>BRUNO VIEIRA</h1>")
    out.append(f'<div class="headline">{e(d["headline"])}</div>')
    out.append(f'<div class="contact">{e(CONTACT_1.format(country=d["country"]))}</div>')
    out.append(f'<div class="contact">{e(CONTACT_2)}</div></header>')

    out.append(f'<h2>{e(d["h_summary"])}</h2>')
    out += [f"<p>{e(p)}</p>" for p in d["summary"]]

    out.append(f'<h2>{e(d["h_skills"])}</h2><div class="skills">')
    out += [f"<div><b>{e(k)}:</b>&nbsp; {e(v)}</div>" for k, v in d["skills"]]
    out.append("</div>")

    out.append(f'<h2>{e(d["h_experience"])}</h2>')
    for j in d["jobs"]:
        out.append('<div class="job"><div class="job-head">')
        out.append(f'<div class="job-title"><b>{e(j["title"])}</b><span class="sep">  —  </span>'
                   f'{e(j["where"])} — {e(j["when"])}</div>')
        if j.get("clients"):
            out.append(f'<div class="clients">{e(j["clients"])}</div>')
        out.append("</div><ul>")
        out += [f"<li>{e(b)}</li>" for b in j["bullets"]]
        out.append("</ul></div>")

    out.append(f'<h2>{e(d["h_education"])}</h2><ul>')
    out += [f"<li>{e(x)}</li>" for x in d["education"]]
    out.append("</ul>")
    out.append(f'<h2>{e(d["h_languages"])}</h2><ul><li class="langs">{e(d["languages"])}</li></ul>')
    out.append("</body></html>")
    return "".join(out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for d in (EN, PT, ES):
            src = os.path.join(tmp, d["file"] + ".html")
            with open(src, "w", encoding="utf-8") as f:
                f.write(render(d))
            dest = os.path.join(ROOT, d["file"])
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={dest}", "file://" + src],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("wrote", dest)


if __name__ == "__main__":
    main()
