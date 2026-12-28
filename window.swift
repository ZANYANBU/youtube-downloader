// The Mac app: one window showing the page that ytdl_app.py serves to this computer.
import AppKit
import WebKit

let page = URL(string: "http://127.0.0.1:8791")!

class App: NSObject, NSApplicationDelegate, WKNavigationDelegate {
    var window: NSWindow!
    let web = WKWebView()

    func applicationDidFinishLaunching(_ note: Notification) {
        // If a server is still finishing a download, this second copy just exits and the window joins the first.
        let server = Process()
        server.executableURL = URL(fileURLWithPath: "/usr/bin/env")
        server.arguments = ["python3", "ytdl_app.py", "--no-browser"]
        server.currentDirectoryURL = Bundle.main.resourceURL
        server.environment = ProcessInfo.processInfo.environment.merging(
            ["PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"]) { $1 }
        server.standardOutput = FileHandle.nullDevice
        server.standardError = FileHandle.nullDevice
        try? server.run()

        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 660, height: 340),
                          styleMask: [.titled, .closable, .miniaturizable, .resizable], backing: .buffered, defer: false)
        window.title = "YouTube Downloader"
        window.minSize = NSSize(width: 460, height: 300)
        window.contentView = web
        window.center()
        window.makeKeyAndOrderFront(nil)
        web.navigationDelegate = self
        web.load(URLRequest(url: page))
        NSApp.activate(ignoringOtherApps: true)
    }

    // The server takes a moment to start: try again until it answers.
    func webView(_ view: WKWebView, didFailProvisionalNavigation nav: WKNavigation!, withError error: Error) {
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { view.load(URLRequest(url: page)) }
    }

    func webView(_ view: WKWebView, didFinish nav: WKNavigation!) { window.makeFirstResponder(view) }

    // Closing the window leaves a running download to finish; the server then closes itself.
    func applicationShouldTerminateAfterLastWindowClosed(_ app: NSApplication) -> Bool { true }
}

// Without an Edit menu, Command-V does not work in the window.
func menu(_ title: String, _ items: [(String, Selector, String)]) -> NSMenuItem {
    let item = NSMenuItem(), menu = NSMenu(title: title)
    for (name, action, key) in items { menu.addItem(withTitle: name, action: action, keyEquivalent: key) }
    item.submenu = menu
    return item
}

let app = NSApplication.shared, delegate = App()
app.setActivationPolicy(.regular)
app.delegate = delegate
app.mainMenu = NSMenu()
app.mainMenu!.addItem(menu("App", [
    ("Hide YouTube Downloader", #selector(NSApplication.hide(_:)), "h"),
    ("Quit YouTube Downloader", #selector(NSApplication.terminate(_:)), "q")]))
app.mainMenu!.addItem(menu("Edit", [
    ("Undo", Selector(("undo:")), "z"), ("Cut", #selector(NSText.cut(_:)), "x"), ("Copy", #selector(NSText.copy(_:)), "c"),
    ("Paste", #selector(NSText.paste(_:)), "v"), ("Select All", #selector(NSText.selectAll(_:)), "a")]))
app.mainMenu!.addItem(menu("Window", [
    ("Close", #selector(NSWindow.performClose(_:)), "w"), ("Minimize", #selector(NSWindow.performMiniaturize(_:)), "m")]))
app.run()
