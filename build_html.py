import os

md_file = "NodeFlow_Documentation.md"
html_file = "index.html"

with open(md_file, "r", encoding="utf-8") as f:
    markdown_content = f.read()

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Node Flow Documentation</title>
    
    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet">
    
    <!-- Prism CSS (Dark Theme) -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/themes/prism-tomorrow.min.css" rel="stylesheet" />
    
    <style>
        :root {{
            --bg-dark: #0f111a;
            --bg-card: #1a1d2d;
            --bg-card-hover: #222639;
            --accent-purple: #7c3aed;
            --accent-purple-glow: rgba(124, 58, 237, 0.4);
            --accent-green: #059669;
            --text-main: #e2e8f0;
            --text-muted: #94a3b8;
            --border-light: rgba(255, 255, 255, 0.08);
        }}

        * {{
            box-sizing: border-box;
            scroll-behavior: smooth;
        }}

        body {{
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-dark);
            color: var(--text-main);
            margin: 0;
            display: flex;
            min-height: 100vh;
            overflow-x: hidden;
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(124, 58, 237, 0.05) 0%, transparent 50%),
                radial-gradient(circle at 85% 30%, rgba(5, 150, 105, 0.05) 0%, transparent 50%);
        }}

        /* Scrollbar */
        ::-webkit-scrollbar {{
            width: 10px;
        }}
        ::-webkit-scrollbar-track {{
            background: var(--bg-dark);
        }}
        ::-webkit-scrollbar-thumb {{
            background: #cbd5e1;
            border-radius: 5px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: #94a3b8;
        }}      

        /* Sidebar Navigation */
        .sidebar {{
            width: 320px;
            height: 100vh;
            position: sticky;
            top: 0;
            padding: 2.5rem 2rem;
            background: rgba(26, 29, 45, 0.75);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-right: 1px solid var(--border-light);
            overflow-y: auto;
            flex-shrink: 0;
            z-index: 10;
        }}

        .sidebar h2 {{
            font-size: 1.2rem;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            color: var(--text-muted);
            margin-bottom: 1.5rem;
            font-weight: 600;
        }}

        .toc-list {{
            list-style: none;
            padding: 0;
            margin: 0;
        }}

        .toc-list li {{
            margin-bottom: 0.5rem;
        }}

        .toc-list a {{
            color: var(--text-muted);
            text-decoration: none;
            font-size: 0.95rem;
            transition: all 0.2s ease;
            display: block;
            padding: 0.4rem 0.8rem;
            border-radius: 6px;
        }}

        .toc-list a:hover, .toc-list a.active {{
            color: #fff;
            background: rgba(124, 58, 237, 0.15);
            transform: translateX(4px);
        }}

        .toc-h3 {{
            padding-left: 1.5rem;
            font-size: 0.85rem !important;
            opacity: 0.8;
        }}

        /* Main Content Area */
        .main-wrapper {{
            flex: 1;
            display: flex;
            justify-content: center;
            padding: 4rem 2rem;
        }}

        .content {{
            max-width: 900px;
            width: 100%;
            line-height: 1.8;
            font-size: 1.05rem;
        }}

        /* Typography */
        h1, h2, h3, h4 {{
            color: #fff;
            margin-top: 3rem;
            margin-bottom: 1rem;
            font-weight: 600;
            scroll-margin-top: 4rem; /* For anchor links */
        }}

        h1 {{
            font-size: 3.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, #fff 0%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-top: 0;
            line-height: 1.2;
            letter-spacing: -1px;
        }}

        h2 {{
            font-size: 2rem;
            border-bottom: 1px solid var(--border-light);
            padding-bottom: 0.75rem;
            position: relative;
        }}

        h2::after {{
            content: '';
            position: absolute;
            bottom: -1px;
            left: 0;
            width: 60px;
            height: 3px;
            background: var(--accent-purple);
            border-radius: 3px;
        }}

        h3 {{
            font-size: 1.4rem;
            color: #e2e8f0;
        }}

        p {{
            margin-bottom: 1.5rem;
        }}

        a {{
            color: #a8b1ff;
            text-decoration: none;
            border-bottom: 1px solid transparent;
            transition: border-color 0.2s ease;
        }}

        a:hover {{
            border-color: #a8b1ff;
        }}

        hr {{
            border: 0;
            height: 1px;
            background: var(--border-light);
            margin: 3rem 0;
        }}

        /* Images */
        img {{
            max-width: 100%;
            border-radius: 12px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.05);
            margin: 2.5rem 0;
            display: block;
            transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }}

        img:hover {{
            transform: scale(1.02) translateY(-5px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.7), 0 0 0 1px rgba(255,255,255,0.1);
        }}

        /* Code Blocks & Inline Code */
        code {{
            font-family: 'Fira Code', monospace;
            font-size: 0.9em;
            background: var(--bg-card);
            padding: 0.2rem 0.4rem;
            border-radius: 4px;
            color: #a5b4fc;
        }}

        pre code {{
            background: transparent;
            padding: 0;
            color: inherit;
        }}

        pre {{
            background: #1e2136 !important;
            padding: 1.5rem !important;
            border-radius: 10px !important;
            overflow-x: auto;
            margin: 2rem 0 !important;
            box-shadow: 0 10px 25px rgba(0,0,0,0.4);
            border: 1px solid var(--border-light);
        }}

        /* Tables */
        .table-container {{
            overflow-x: auto;
            margin: 2rem 0;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            border: 1px solid var(--border-light);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--bg-card);
        }}

        th, td {{
            padding: 1rem 1.2rem;
            text-align: left;
            border-bottom: 1px solid var(--border-light);
        }}

        th {{
            background: rgba(255, 255, 255, 0.03);
            font-weight: 600;
            color: #fff;
            text-transform: uppercase;
            font-size: 0.85rem;
            letter-spacing: 0.5px;
        }}

        tr:last-child td {{
            border-bottom: none;
        }}

        tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}

        /* Blockquotes */
        blockquote {{
            margin: 2rem 0;
            padding: 1.5rem 2rem;
            background: rgba(124, 58, 237, 0.08);
            border-left: 4px solid var(--accent-purple);
            border-radius: 0 10px 10px 0;
            position: relative;
        }}
        
        blockquote *:last-child {{
            margin-bottom: 0;
        }}
        
        blockquote *:first-child {{
            margin-top: 0;
        }}

        /* Lists */
        ul, ol {{
            padding-left: 1.5rem;
            margin-bottom: 1.5rem;
        }}

        li {{
            margin-bottom: 0.5rem;
        }}

        li::marker {{
            color: var(--accent-purple);
        }}

        /* Mermaid Wrapper styling */
        .mermaid {{
            background: var(--bg-card);
            padding: 2rem;
            border-radius: 10px;
            margin: 2rem 0;
            border: 1px solid var(--border-light);
            display: flex;
            justify-content: center;
            overflow-x: auto;
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
        }}

        /* Responsive */
        @media (max-width: 1000px) {{
            body {{
                flex-direction: column;
            }}
            .sidebar {{
                width: 100%;
                height: auto;
                position: relative;
                padding: 1.5rem;
                border-right: none;
                border-bottom: 1px solid var(--border-light);
            }}
            .main-wrapper {{
                padding: 2rem 1.5rem;
            }}
            h1 {{
                font-size: 2.5rem;
            }}
        }}
    </style>
</head>
<body>

    <!-- Sidebar TOC -->
    <aside class="sidebar">
        <h2>Contents</h2>
        <ul id="toc" class="toc-list">
            <!-- Populated by JS -->
        </ul>
    </aside>

    <!-- Main Content -->
    <main class="main-wrapper">
        <div id="content" class="content">
            <!-- Markdown content will be rendered here -->
        </div>
    </main>

    <!-- Raw Markdown Content (Hidden) -->
    <script id="markdown-source" type="text/markdown">
{markdown_content}
    </script>

    <!-- Scripts -->
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/prism.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/prism/1.29.0/components/prism-csharp.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>

    <script>
        document.addEventListener('DOMContentLoaded', () => {{
            const markdownSource = document.getElementById('markdown-source').textContent;
            const contentDiv = document.getElementById('content');
            
            // Configure marked properly for github-style markdown
            marked.setOptions({{
                gfm: true,
                breaks: true
            }});
            
            // Parse Markdown
            contentDiv.innerHTML = marked.parse(markdownSource);

            // Wrap tables in responsive containers
            document.querySelectorAll('table').forEach(table => {{
                const wrapper = document.createElement('div');
                wrapper.className = 'table-container';
                table.parentNode.insertBefore(wrapper, table);
                wrapper.appendChild(table);
            }});

            // Convert mermaid code blocks to mermaid divs
            document.querySelectorAll('code.language-mermaid').forEach(el => {{
                const pre = el.parentNode;
                const div = document.createElement('div');
                div.className = 'mermaid';
                div.textContent = el.textContent;
                pre.parentNode.replaceChild(div, pre);
            }});

            // Initialize Mermaid with dark theme
            mermaid.initialize({{ 
                startOnLoad: true, 
                theme: 'dark',
                themeVariables: {{
                    fontFamily: 'Inter',
                    primaryColor: '#1a1d2d',
                    primaryTextColor: '#e2e8f0',
                    primaryBorderColor: '#7c3aed',
                    lineColor: '#94a3b8',
                    secondaryColor: '#059669',
                    tertiaryColor: '#1e2136'
                }}
            }});

            // Build Table of Contents dynamically
            const toc = document.getElementById('toc');
            const headings = contentDiv.querySelectorAll('h2, h3');
            
            // First remove the manual TOC that comes from markdown (if it exists)
            const tableOfContentsHeader = Array.from(headings).find(h => h.textContent.includes('Table of Contents'));
            if (tableOfContentsHeader) {{
                let next = tableOfContentsHeader.nextElementSibling;
                while (next && next.tagName !== 'H2') {{
                    const toRemove = next;
                    next = next.nextElementSibling;
                    toRemove.remove();
                }}
                tableOfContentsHeader.remove();
            }}

            // Re-fetch headings after removing manual TOC
            const activeHeadings = contentDiv.querySelectorAll('h2, h3');
            
            activeHeadings.forEach(h => {{
                if (!h.id) {{
                    h.id = h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, '-');
                }}
                
                const li = document.createElement('li');
                li.className = h.tagName.toLowerCase() === 'h2' ? 'toc-h2' : 'toc-h3';
                
                const a = document.createElement('a');
                a.href = '#' + h.id;
                a.textContent = h.textContent;
                
                li.appendChild(a);
                toc.appendChild(li);
            }});

            // Highlight Code
            Prism.highlightAll();
        }});
    </script>
</body>
</html>
"""

with open(html_file, "w", encoding="utf-8") as f:
    f.write(html_template)

print("Generated index.html successfully.")
