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

    /// "A", "A and B", "A, B and C", with the joining words in the app's
    /// language ("和" / "et" / ...). `l10n.list.and` is a format with two %@.
    public static func join(_ names: [String]) -> String {
        guard let last = names.last else { return "" }
        if names.count == 1 { return last }
        let head = names.dropLast().joined(separator: t("l10n.list.separator"))
        return String(format: t("l10n.list.and"), head, last)
    }

    /// One of two wordings by count, for languages that inflect the noun
    /// ("1 step" / "2 steps"). Keys are the English singular and plural.
    public static func plural(_ count: Int, _ singular: String, _ plural: String) -> String {
        count == 1 ? t(singular) : t(plural)
    }
}
