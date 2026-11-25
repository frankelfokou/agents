---
name: rust-loop
description: |
  Verify a Rust change end to end with fmt, clippy, tests and feature
  combinations, keeping the diff minimal. Use when editing Rust code, when a
  cargo build or test fails, or before declaring a Rust task complete.
---

# Rust: il ciclo di verifica

In Rust "compila" non basta: fmt, clippy e test coprono problemi diversi e
vanno eseguiti tutti prima di dire che una modifica è finita.

## Quando usarla

| Situazione                                     | Usa questa skill              |
| ---------------------------------------------- | ----------------------------- |
| Modifica a codice Rust, anche piccola          | sì                            |
| Build o test che fallisce                      | sì, per localizzare il guasto |
| Refactor di API pubblica o di tratti           | sì                            |
| Solo lettura o revisione senza eseguire codice | usa la skill di review        |

## Procedura

1. `cargo fmt` (o `cargo fmt -- --check` in CI). Non discutere lo stile a mano.
2. `cargo clippy --all-targets --all-features -- -D warnings`.
3. `cargo test --all-features`, poi `cargo test --doc` se ci sono esempi.
4. Se il crate ha feature opzionali: `cargo check --no-default-features`.
5. Se cross-compili: `cargo check --target <triple>` con il target installato.
6. Correggi l'errore, non il sintomo. Ripeti dal punto 1 dopo ogni modifica.

## Regole di intervento

- Diff minimo: niente riformattazioni o refactor non richiesti nello stesso
  cambiamento.
- `#[allow(...)]` solo con un commento che spiega perché, e mai su un intero
  modulo per nascondere un warning.
- Non cambiare la firma pubblica per soddisfare clippy: valuta se il warning
  segnala un problema reale.
- Nelle librerie preferisci `?` e tipi di errore espliciti a `unwrap`/`expect`.
- `unsafe` solo se necessario, con blocco `// SAFETY:` che giustifichi gli
  invarianti.
- Non aggiornare dipendenze per far passare i test, a meno che la causa sia
  davvero una dipendenza.

## Comandi utili

```sh
cargo fmt
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-features
cargo test --doc
cargo test modulo::test -- --nocapture
cargo check --no-default-features
cargo tree -d # dipendenze duplicate
cargo audit   # se installato
```

## Nota sull'ambiente

Su questa macchina `cargo` viene da Homebrew e `rustup toolchain list` è vuoto:
non lanciare `rustup component add` o `rustup update` aspettandoti un toolchain
gestito da rustup. Per i componenti mancanti usa Homebrew.

## Cosa non fare

- Non dichiarare finito un task con clippy che emette warning.
- Non silenziare un test fallito con `#[ignore]` senza spiegazione.
- Non eseguire `cargo fmt` su un file che non hai toccato: sporca il diff.
- Non introdurre `unwrap()` in codice di libreria solo per compilare.

## Criteri di verifica

- `cargo fmt --check`, clippy `-D warnings` e `cargo test --all-features`
  passano, oppure il residuo è spiegato e circoscritto.
- Il diff contiene solo le righe necessarie alla modifica.
