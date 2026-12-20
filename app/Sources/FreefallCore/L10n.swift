import Foundation

/// The app's interface strings.
///
/// SwiftUI's `Text("…")` / `Button("…")` look up their literal in
/// `Localizable.strings` on their own; strings that flow through Swift code
/// (models, notices, status lines) come here. The key is the English source
/// text, which is also the fallback when a translation is missing, so tests
/// and untranslated languages keep the exact English wording.
public enum L10n {
    /// The translation of `key` for the language the bundle loaded
    /// (`AppLanguage.bootstrap()` picked it), else `key` itself.
    public static func t(_ key: String) -> String {
        Bundle.main.localizedString(forKey: key, value: key, table: nil)
    }

    /// A translation with printf-style arguments, e.g. `L10n.f("%d notes", n)`.
    public static func f(_ key: String, _ args: CVarArg...) -> String {
        String(format: t(key), arguments: args)
    }
}