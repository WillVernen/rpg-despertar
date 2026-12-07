"""
Fragmentos de Memória (BIBLIA.md §Fragmentos). O contador é escondido do jogador.

Cada fragmento: `numero` (1–9, ordem da bíblia), `origem` (onde se obtém) e
`flashback` (linhas curtas). Palavras com gênero do protagonista usam marcadores
resolvidos por `core.fragmentos.texto_flashback`: {Arquiteto}, {arquiteto}.
"""

FRAGMENTOS_PARA_FINAL_3 = 6

FRAGMENTOS = {
    "anel_estatua": {
        "numero": 1,
        "origem": "Prólogo: pegar o anel na estátua",
        "flashback": [
            "Mãos enluvadas colocam o anel no seu dedo.",
            "Uma voz grave: 'Vigie, para que eles possam esquecer.'",
        ],
    },
    "diario_guardas": {
        "numero": 2,
        "origem": "Prólogo: ler o diário dos guardas",
        "flashback": [
            "Uma mulher de jaleco cinza se debruça sobre você, chorando.",
            "'Me perdoe. Acorde antes deles.'",
        ],
    },
    "bastiao": {
        "numero": 3,
        "origem": "Cap. 1: misericórdia a Bastião (ou resgate no Cap. 2)",
        "flashback": [
            "Um guarda jovem, de farda limpa, bate continência.",
            "'Às suas ordens, {Arquiteto}.'",
        ],
    },
    "adaga_elara": {
        "numero": 4,
        "origem": "Cap. 1: examinar a adaga do bilhete de Elara",
        "flashback": [
            "Você entrega esta adaga a alguém.",
            "'Se eu esquecer quem sou, use isto para me lembrar.'",
        ],
    },
    "palavras_heitor": {
        "numero": 5,
        "origem": "Cap. 1: ouvir as últimas palavras de Heitor",
        "flashback": [
            "'Você jurou que a comporta era segura...'",
            "'Eu acreditei em você.'",
        ],
    },
    "cancao_teo": {
        "numero": 6,
        "origem": "Cap. 2: conversar 3 vezes com Teo",
        "flashback": [
            "Você assina um formulário. Do outro lado do vidro, um garoto canta.",
            "'Procedimento autorizado. {Arquiteto}.'",
        ],
    },
    "planta_farol": {
        "numero": 7,
        "origem": "Cap. 2: resolver o enigma do Andar da Construção",
        "flashback": [
            "Tinta fresca na planta do Farol. Solano apoia a mão no seu ombro.",
            "'Ninguém nunca mais vai sofrer.'",
        ],
    },
    "ficha_arquivo": {
        "numero": 8,
        "origem": "Cap. 2: encontrar a própria ficha no Arquivo",
        "flashback": [
            "Uma sala branca. Rostos que você conhecia não olham para você.",
            "'{Arquiteto}. Extração total. Motivo: traição.'",
        ],
    },
    "memoria_verdadeira": {
        "numero": 9,
        "origem": "Cap. 3: reconhecer a memória verdadeira na Câmara da Luz",
        "flashback": [
            "A alavanca da comporta está fria sob a sua mão.",
            "Você sabe o que vai acontecer. E puxa mesmo assim.",
        ],
    },
}
