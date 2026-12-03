import SwiftUI

/// AppAgent iOS planner (BoduareLabs) - pianifica goal, testa VLM, mostra passi.
/// Limite onesto iOS: niente controllo sistema come Android Accessibility (sandbox Apple).
/// Uso in ditta: pianifica su iPhone, esegui su Android/Mac.
@main
struct AppAgentPlannerApp: App {
  var body: some Scene { WindowGroup { PlannerView() } }
}
struct Step_: Identifiable { let id = UUID(); var text: String }
struct PlannerView: View {
  @State private var goal = ""
  @State private var vlm = "http://127.0.0.1:8080"
  @State private var steps: [Step_] = []
  @State private var status = "iOS = planner only (sandbox Apple)."
  var body: some View {
    NavigationView {
      VStack(alignment: .leading, spacing: 10) {
        Text("AppAgent Planner (iOS)").font(.headline)
        TextField("Goal: es. apri Note e scrivi ciao", text: $goal).textFieldStyle(.roundedBorder)
        TextField("VLM endpoint", text: $vlm).textFieldStyle(.roundedBorder).font(.caption)
        HStack {
          Button("Piano locale") { plan() }
            .buttonStyle(.borderedProminent)
          Button("Test VLM") { test() }
            .buttonStyle(.bordered)
        }
        Text(status).font(.caption).foregroundColor(.gray)
        List(steps) { s in Text(s.text).font(.body) }
        Spacer()
      }.padding()
    }
  }
  private func plan() {
    let g = goal.lowercased()
    var p: [String] = []
    if g.contains("note") || g.contains("textedit") { p = ["click {x:512,y:300}", "type {text: " + goal + "}"]; }
    else if g.isEmpty { status = "Scrivi un goal."; return }
    else { p = ["screenshot", "ground \"" + goal + "\"", "click {x:512,y:512}"]; }
    steps = p.map { Step_(text: $0) }
    status = "Piano locale pronto (stesso formato Android/Mac)."
  }
  private func test() {
    guard let u = URL(string: vlm + "/api/tags") else { status = "URL VLM non valido."; return }
    status = "Provo VLM..."
    URLSession.shared.dataTask(with: u) { d, _, _ in
      DispatchQueue.main.async {
        if d != nil { status = "VLM raggiungibile." } else { status = "VLM non raggiungibile." }
      }
    }.resume()
  }
}
