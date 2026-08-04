#!/usr/bin/env python3
"""verify_consistency.py — Cross-validate generated file claims against a source file.

Protocolo Anti-Hallucination File Ops (Fase 3): extrai claims atomicos do arquivo
gerado e verifica se cada um tem correspondencia exata no arquivo fonte.

Funciona com qualquer tipo de arquivo texto: Python, Markdown, YAML, JSON,
JavaScript, TypeScript, Rust, C++, plain text, etc.

Usage:
    uv run python verify_consistency.py <source> <generated>
    uv run python verify_consistency.py <source> -  # generated via stdin

Output: JSON com matriz verified/unverified + confidence score.
Exit code: 0 se confidence >= threshold, 1 caso contrario.

Fundamentacao:
    - MARCH (arxiv 2603.24579, 2026): checker isolado sem acesso ao solver
    - GSAR (arxiv 2604.23366, 2026): verificacao tipada de grounding
    - Digital Applied (Apr 2026): RAG + span-level verification reduz 75-90%
"""

from __future__ import annotations

import ast
import json
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

# --- Types -------------------------------------------------------------------

type ClaimType = str
"""Tipo de claim: 'import', 'function_name', 'class_name', 'string_literal',
'numeric_constant', 'decorator', 'variable_name', 'identifier',
'url', 'header', 'code_span'."""

CONFIDENCE_THRESHOLD: Final[float] = 0.90
"""Threshold minimo para passar verificacao."""

# Extensoes que usam parser Python (AST)
_PYTHON_EXTENSIONS: Final[frozenset[str]] = frozenset({".py", ".pyi", ".pyx"})

# Regex para tokens em qualquer linguagem
_RE_IDENTIFIER: Final = re.compile(r"\b[a-zA-Z_][a-zA-Z0-9_]{2,}\b")
_RE_STRING_SINGLE: Final = re.compile(r"'([^'\\]*(?:\\.[^'\\]*)*)'")
_RE_STRING_DOUBLE: Final = re.compile(r'"([^"\\]*(?:\\.[^"\\]*)*)"')
_RE_STRING_BACKTICK: Final = re.compile(r"`([^`\\]*(?:\\.[^`\\]*)*)`")
_RE_NUMERIC: Final = re.compile(r"\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b")
_RE_URL: Final = re.compile(
    r'https?://[^\s<>"\')\]]+|www\.[^\s<>"\')\]]+|[^\s<>"\')\]]+\.(?:com|org|net|io|dev|gov|edu|br)/[^\s<>"\')\]]*'
)
_RE_MARKDOWN_HEADER: Final = re.compile(r"^#{1,6}\s+(.+)$", re.MULTILINE)
_RE_MARKDOWN_LINK: Final = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")

# Strings triviais que nao sao claims uteis
_TRIVIAL_STRINGS: Final[frozenset[str]] = frozenset(
    {
        "",
        " ",
        "utf-8",
        "utf8",
        "ascii",
        "latin1",
        "latin-1",
        "r",
        "w",
        "a",
        "rb",
        "wb",
        "x",
        "rt",
        "wt",
    }
)


# --- Immutable Data ----------------------------------------------------------


@dataclass(frozen=True)
class Claim:
    """Um claim atomico extraido do arquivo gerado."""

    claim_type: ClaimType
    value: str
    line: int
    context: str = ""  # linha ao redor para debugging

    @property
    def fingerprint(self) -> str:
        """Identificador unico para deduplicacao."""
        return f"{self.claim_type}:{self.value}"


@dataclass(frozen=True)
class VerificationResult:
    """Resultado da verificacao de um claim."""

    claim: Claim
    verified: bool
    match_line: int = 0
    match_exact: bool = False


@dataclass(frozen=True)
class ConsistencyReport:
    """Relatorio completo de consistencia."""

    source_path: str
    generated_path: str
    total_claims: int
    verified_claims: int
    unverified_claims: int
    results: tuple[VerificationResult, ...]
    confidence: float
    passed: bool

    @property
    def unverified(self) -> tuple[VerificationResult, ...]:
        """Apenas claims nao verificados."""
        return tuple(r for r in self.results if not r.verified)

    def to_json(self) -> str:
        """Serializar para JSON formatado."""
        return json.dumps(
            {
                "source_path": self.source_path,
                "generated_path": self.generated_path,
                "total_claims": self.total_claims,
                "verified_claims": self.verified_claims,
                "unverified_claims": self.unverified_claims,
                "confidence": round(self.confidence, 4),
                "passed": self.passed,
                "unverified": [
                    {
                        "type": r.claim.claim_type,
                        "value": r.claim.value,
                        "line_generated": r.claim.line,
                        "context": r.claim.context,
                    }
                    for r in self.unverified
                ],
            },
            indent=2,
            ensure_ascii=False,
        )


# ===========================================================================
# Claim Extraction — Language-Agnostic
# ===========================================================================


def _detect_language(filepath: str) -> str:
    """Detecta linguagem baseada na extensao do arquivo.

    Args:
        filepath: Caminho do arquivo.

    Returns:
        'python' ou 'generic'.
    """
    suffix = Path(filepath).suffix.lower()
    return "python" if suffix in _PYTHON_EXTENSIONS else "generic"


def extract_claims(code: str, filepath: str = "") -> tuple[Claim, ...]:
    """Extrai claims de qualquer arquivo texto.

    Dispatcher: usa AST para Python, regex para o resto.

    Args:
        code: Conteudo completo do arquivo.
        filepath: Caminho do arquivo (para detectar linguagem).

    Returns:
        Tuple imutavel de Claims.
    """
    lang = _detect_language(filepath)
    if lang == "python":
        python_claims = _extract_python_claims(code)
        generic_claims = _extract_generic_claims(code)
        return python_claims + generic_claims
    return _extract_generic_claims(code)


# --- Python-specific extraction (AST) ----------------------------------------


def _extract_python_claims(code: str) -> tuple[Claim, ...]:
    """Extrai claims via AST parser Python."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return ()
    return _py_extract_imports(tree) + _py_extract_names(tree)


def _py_extract_imports(tree: ast.AST) -> tuple[Claim, ...]:
    """Extrai todos os imports como claims."""
    claims: list[Claim] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                claims.append(
                    Claim(claim_type="import", value=alias.name, line=node.lineno)
                )
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                full = f"{module}.{alias.name}" if module else alias.name
                claims.append(Claim(claim_type="import", value=full, line=node.lineno))

    return tuple(claims)


def _py_extract_names(tree: ast.AST) -> tuple[Claim, ...]:
    """Extrai nomes de funcoes, classes, variaveis e decorators."""
    claims: list[Claim] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            claims.append(
                Claim(claim_type="function_name", value=node.name, line=node.lineno)
            )
            for d in node.decorator_list:
                claims.append(
                    Claim(
                        claim_type="decorator",
                        value=_py_decorator_name(d),
                        line=node.lineno,
                    )
                )
        elif isinstance(node, ast.ClassDef):
            claims.append(
                Claim(claim_type="class_name", value=node.name, line=node.lineno)
            )
            for d in node.decorator_list:
                claims.append(
                    Claim(
                        claim_type="decorator",
                        value=_py_decorator_name(d),
                        line=node.lineno,
                    )
                )
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    claims.append(
                        Claim(
                            claim_type="variable_name",
                            value=target.id,
                            line=node.lineno,
                        )
                    )

    return tuple(claims)


def _py_decorator_name(node: ast.expr) -> str:
    """Extrai nome de um decorator node."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_py_decorator_name(node.value)}.{node.attr}"
    if isinstance(node, ast.Call):
        return _py_decorator_name(node.func)
    return "?"


# --- Generic extraction (regex, works for any language) ----------------------


def _extract_generic_claims(code: str) -> tuple[Claim, ...]:
    """Extrai claims de qualquer arquivo texto usando regex.

    Extrai: identificadores, strings, numeros, URLs, headers markdown.
    """
    lines = code.split("\n")
    claims: list[Claim] = []

    claims.extend(_extract_strings_generic(code, lines))
    claims.extend(_extract_identifiers_generic(code, lines))
    claims.extend(_extract_numeric_generic(code, lines))
    claims.extend(_extract_urls_generic(code, lines))

    return tuple(claims)


def _extract_strings_generic(code: str, lines: list[str]) -> list[Claim]:
    """Extrai todas as strings literais (single, double, backtick quotes)."""
    claims: list[Claim] = []

    for pattern in [
        _RE_STRING_DOUBLE,
        _RE_STRING_SINGLE,
        _RE_STRING_BACKTICK,
    ]:
        for match in pattern.finditer(code):
            value = match.group(1)
            if not value or value in _TRIVIAL_STRINGS:
                continue
            if len(value) < 3 and value.isascii() and value.isalpha():
                continue  # strings muito curtas tipo 'x', 'ok'
            line_num = _line_number(code, match.start())
            claims.append(
                Claim(
                    claim_type="string_literal",
                    value=value[:200],
                    line=line_num,
                    context=lines[line_num - 1].strip()[:120]
                    if line_num <= len(lines)
                    else "",
                )
            )

    return claims


def _extract_identifiers_generic(code: str, lines: list[str]) -> list[Claim]:
    """Extrai identificadores significativos (>=3 chars, nao keywords comuns)."""
    claims: list[Claim] = []
    seen: set[str] = set()

    for match in _RE_IDENTIFIER.finditer(code):
        word = match.group(0)
        if len(word) < 3 or word in seen:
            continue
        # Pula palavras muito comuns em qualquer linguagem
        if word.lower() in _COMMON_KEYWORDS:
            continue
        seen.add(word)
        line_num = _line_number(code, match.start())
        claims.append(
            Claim(
                claim_type="identifier",
                value=word,
                line=line_num,
                context=lines[line_num - 1].strip()[:120]
                if line_num <= len(lines)
                else "",
            )
        )

    return claims


def _extract_numeric_generic(code: str, lines: list[str]) -> list[Claim]:
    """Extrai constantes numericas nao-triviais."""
    claims: list[Claim] = []
    seen: set[str] = set()

    for match in _RE_NUMERIC.finditer(code):
        value = match.group(0)
        # Pula 0, 1, -1, 2 (muito comuns para serem claims uteis)
        try:
            num = float(value)
            if num in (0.0, 1.0, -1.0, 2.0) and "." not in value:
                continue
        except ValueError:
            continue
        if value in seen:
            continue
        seen.add(value)
        line_num = _line_number(code, match.start())
        claims.append(
            Claim(
                claim_type="numeric_constant",
                value=value,
                line=line_num,
                context=lines[line_num - 1].strip()[:120]
                if line_num <= len(lines)
                else "",
            )
        )

    return claims


def _extract_urls_generic(code: str, lines: list[str]) -> list[Claim]:
    """Extrai URLs e caminhos de arquivo."""
    claims: list[Claim] = []
    seen: set[str] = set()

    for match in _RE_URL.finditer(code):
        value = match.group(0).strip()
        if value in seen or len(value) < 8:
            continue
        seen.add(value)
        line_num = _line_number(code, match.start())
        claims.append(
            Claim(
                claim_type="url",
                value=value,
                line=line_num,
                context=lines[line_num - 1].strip()[:120]
                if line_num <= len(lines)
                else "",
            )
        )

    return claims


def _line_number(code: str, pos: int) -> int:
    """Calcula numero da linha (1-indexed) para uma posicao no texto.

    Args:
        code: Texto completo.
        pos: Posicao do caractere.

    Returns:
        Numero da linha.
    """
    return code[:pos].count("\n") + 1


# Palavras-chave comuns que nao sao claims uteis
_COMMON_KEYWORDS: Final[frozenset[str]] = frozenset(
    {
        # Python
        "def",
        "class",
        "import",
        "from",
        "return",
        "None",
        "True",
        "False",
        "self",
        "cls",
        "not",
        "and",
        "or",
        "for",
        "while",
        "with",
        "try",
        "except",
        "finally",
        "raise",
        "yield",
        "pass",
        "break",
        "continue",
        # JavaScript/TypeScript
        "const",
        "let",
        "var",
        "function",
        "async",
        "await",
        "export",
        "default",
        "null",
        "undefined",
        "typeof",
        "instanceof",
        "this",
        "new",
        "delete",
        # Rust
        "pub",
        "fn",
        "struct",
        "impl",
        "enum",
        "mut",
        "ref",
        "where",
        "dyn",
        "unsafe",
        "extern",
        "crate",
        "super",
        "Self",
        # C/C++
        "int",
        "char",
        "float",
        "double",
        "void",
        "long",
        "short",
        "unsigned",
        "signed",
        "auto",
        "register",
        "static",
        "volatile",
        "sizeof",
        "typedef",
        # Markdown / YAML
        "the",
        "but",
        "you",
        "all",
        "can",
        "had",
        "her",
        "was",
        "one",
        "our",
        "out",
        "has",
        "have",
        "are",
        "did",
        "get",
        "got",
        "put",
        "set",
        "see",
        "use",
        "may",
        # Go
        "func",
        "type",
        "package",
        "chan",
        "map",
        "defer",
        "error",
        # Java
        "public",
        "private",
        "protected",
        "final",
        "abstract",
        "interface",
        "extends",
        "implements",
        "throws",
    }
)


# ===========================================================================
# Source Indexing
# ===========================================================================


def index_source(source_code: str, filepath: str = "") -> frozenset[str]:
    """Cria um indice de busca exata no codigo fonte.

    Args:
        source_code: Conteudo completo do arquivo fonte.
        filepath: Caminho para deteccao de linguagem.

    Returns:
        Conjunto imutavel (frozenset) de strings indexadas.
    """
    all_claims = extract_claims(source_code, filepath)

    index: set[str] = set()
    for claim in all_claims:
        index.add(claim.value)
        if claim.claim_type == "import" and "." in claim.value:
            index.add(claim.value.split(".")[-1])

    return frozenset(index)


def index_source_imports(source_code: str) -> frozenset[str]:
    """Cria um indice especifico para verificacao de imports.

    Extrai todos os imports do fonte e indexa tanto o import completo
    quanto prefixos de modulos.

    Args:
        source_code: Conteudo completo do arquivo fonte.

    Returns:
        Conjunto de strings de imports + prefixos de modulos.
    """
    source_claims = extract_claims(source_code)
    import_claims = (c for c in source_claims if c.claim_type == "import")

    index: set[str] = set()
    for claim in import_claims:
        index.add(claim.value)
        if "." in claim.value:
            parts = claim.value.split(".")
            for i in range(1, len(parts)):
                index.add(".".join(parts[:i]))

    return frozenset(index)


def search_exact(source_code: str, search_term: str) -> bool:
    """Busca exata por uma string no codigo fonte.

    Args:
        source_code: Conteudo do arquivo fonte.
        search_term: String a buscar.

    Returns:
        True se encontrada, False caso contrario.
    """
    return search_term in source_code


# ===========================================================================
# Verification
# ===========================================================================


def _verify_import_claim(
    claim: Claim,
    source_imports: frozenset[str],
    source_index: frozenset[str],
    source_code: str,
) -> VerificationResult:
    """Verifica um claim de tipo import contra os indices do fonte."""
    if claim.value in source_imports:
        return VerificationResult(claim=claim, verified=True, match_exact=True)

    if "." not in claim.value:
        return VerificationResult(claim=claim, verified=False)

    parts = claim.value.split(".")
    for i in range(1, len(parts)):
        prefix = ".".join(parts[:i])
        if prefix in source_imports:
            leaf = parts[-1]
            if leaf in source_index:
                return VerificationResult(claim=claim, verified=True, match_exact=False)

    if search_exact(source_code, claim.value):
        return VerificationResult(claim=claim, verified=True, match_exact=True)

    return VerificationResult(claim=claim, verified=False)


def verify_claim(
    claim: Claim,
    source_index: frozenset[str],
    source_imports: frozenset[str],
    source_code: str,
) -> VerificationResult:
    """Verifica um claim contra os indices do fonte e busca exata.

    Args:
        claim: Claim a ser verificado.
        source_index: Indice de nomes/strings do arquivo fonte.
        source_imports: Indice especifico de imports do fonte.
        source_code: Conteudo completo do fonte para busca exata.

    Returns:
        VerificationResult com status de verificacao.
    """
    # Passo 1: busca no indice (rapida)
    if claim.value in source_index:
        return VerificationResult(claim=claim, verified=True, match_exact=True)

    # Passo 2: para imports, usa verificacao especializada
    if claim.claim_type == "import":
        return _verify_import_claim(claim, source_imports, source_index, source_code)

    # Passo 3: busca exata no texto completo
    if search_exact(source_code, claim.value):
        return VerificationResult(claim=claim, verified=True, match_exact=True)

    # Passo 4: para strings longas, busca substring (menos confiavel)
    if (
        claim.claim_type == "string_literal"
        and len(claim.value) > 10
        and search_exact(source_code, claim.value[:30])
    ):
        return VerificationResult(claim=claim, verified=True, match_exact=False)

    return VerificationResult(claim=claim, verified=False)


def verify_all(
    generated_claims: Sequence[Claim],
    source_index: frozenset[str],
    source_imports: frozenset[str],
    source_code: str,
) -> tuple[VerificationResult, ...]:
    """Verifica todos os claims do gerado contra o fonte."""
    return tuple(
        verify_claim(claim, source_index, source_imports, source_code)
        for claim in generated_claims
    )


# ===========================================================================
# Reporting
# ===========================================================================


def compute_confidence(results: tuple[VerificationResult, ...]) -> float:
    """Calcula score de confianca baseado na proporcao de claims verificados.

    Args:
        results: Resultados de verificacao.

    Returns:
        Score entre 0.0 e 1.0.
    """
    if not results:
        return 1.0
    verified = sum(1 for r in results if r.verified)
    return verified / len(results)


def build_report(
    source_path: str,
    generated_path: str,
    generated_code: str,
    source_code: str,
) -> ConsistencyReport:
    """Constroi relatorio completo de consistencia.

    Args:
        source_path: Caminho do arquivo fonte.
        generated_path: Caminho do arquivo gerado.
        generated_code: Conteudo do arquivo gerado.
        source_code: Conteudo do arquivo fonte.

    Returns:
        ConsistencyReport imutavel.
    """
    all_claims = extract_claims(generated_code, generated_path)

    deduped = _deduplicate(all_claims)
    source_index = index_source(source_code, source_path)
    source_imports = index_source_imports(source_code)
    results = verify_all(deduped, source_index, source_imports, source_code)
    confidence = compute_confidence(results)
    verified = sum(1 for r in results if r.verified)

    return ConsistencyReport(
        source_path=source_path,
        generated_path=generated_path,
        total_claims=len(results),
        verified_claims=verified,
        unverified_claims=len(results) - verified,
        results=results,
        confidence=confidence,
        passed=confidence >= CONFIDENCE_THRESHOLD,
    )


def _deduplicate(claims: tuple[Claim, ...]) -> tuple[Claim, ...]:
    """Remove claims duplicados por fingerprint."""
    seen: set[str] = set()
    unique: list[Claim] = []
    for claim in claims:
        if claim.fingerprint not in seen:
            seen.add(claim.fingerprint)
            unique.append(claim)
    return tuple(unique)


# ===========================================================================
# IO (impure, isolated)
# ===========================================================================


def read_file_safe(path: str) -> str | None:
    """Le arquivo com tratamento de erro.

    Args:
        path: Caminho do arquivo.

    Returns:
        Conteudo ou None se erro.
    """
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: Cannot read {path}: {exc}", file=sys.stderr)
        return None


# ===========================================================================
# Entry Point
# ===========================================================================


def main(argv: Sequence[str]) -> int:
    """Entry point principal.

    Args:
        argv: Argumentos de linha de comando.

    Returns:
        0 se passou, 1 se falhou, 2 se erro de uso.
    """
    if len(argv) < 3:
        print(
            "Usage: verify_consistency.py <source> <generated>",
            file=sys.stderr,
        )
        return 2

    source_path = argv[1]
    generated_path = argv[2]

    source_code = read_file_safe(source_path)
    if source_code is None:
        return 2

    if generated_path == "-":
        generated_code = sys.stdin.read()
        generated_label = "<stdin>"
    else:
        generated_code = read_file_safe(generated_path)
        if generated_code is None:
            return 2
        generated_label = generated_path

    report = build_report(source_path, generated_label, generated_code, source_code)
    print(report.to_json())

    if not report.passed:
        print(
            f"\nFAILED: confidence={report.confidence:.2%} < threshold={CONFIDENCE_THRESHOLD:.0%}",
            file=sys.stderr,
        )
        print(
            f"  Verified: {report.verified_claims}/{report.total_claims}",
            file=sys.stderr,
        )
        print("  Unverified claims:", file=sys.stderr)
        for r in report.unverified:
            print(
                f"    [{r.claim.claim_type}] {r.claim.value!r} "
                f"(line {r.claim.line} generated)",
                file=sys.stderr,
            )
        return 1

    print(
        f"\nPASSED: confidence={report.confidence:.2%} "
        f"({report.verified_claims}/{report.total_claims} claims verified)",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
