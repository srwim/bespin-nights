using SwgLaunchpad.Core.Services;
if (args is ["--check-launch", var expectedPort]) {
    var login = File.ReadAllText("login.cfg");
    return login.Contains("loginServerAddress0=127.0.0.1") && login.Contains($"loginServerPort0={expectedPort}") ? 0 : 1;
}
var client = new RegistryClient();
var port = int.Parse(Environment.GetEnvironmentVariable("BESPIN_SMOKE_PORT") ?? "8787");
var registry = await client.GetRegistryAsync($"http://127.0.0.1:{port}/registry.json");
var m = await client.GetManifestAsync(registry.Servers.First().ManifestUrl);
if (m.Auth.RegisterUrl != "https://arok.ai/bespin-nights/#register") throw new Exception("Missing registration URL");
if (m.ServerId != "bespin-nights-lab") throw new Exception("Expected fixture mode");
if (await ServerStatusService.CheckAsync(m.Login.Host,m.Login.Port) != ServerOnlineState.Online)
    throw new Exception("Login probe failed");
foreach (var entry in registry.Servers.Skip(1)) {
    var sister = await client.GetManifestAsync(entry.ManifestUrl);
    if (sister.Engine is not ("Source" or "Holocore")) throw new Exception("Unexpected engine");
    if (await new PopulationService().GetPopulationAsync(sister.StatusUrl) is null) throw new Exception("No count for " + sister.Name);
}
var online = await new PopulationService().GetPopulationAsync(m.StatusUrl);
if (online is null or < 0 or > 116) throw new Exception("Bad count");
using var http = new HttpClient();
var fromPort = await new PopulationService().GetPopulationAsync(await http.GetStringAsync($"http://127.0.0.1:{port}/status-port"));
if (fromPort is null || fromPort < online || fromPort > 116) throw new Exception("Bad Core3 port count");
var dir = Directory.CreateTempSubdirectory("bespin-smoke-").FullName;
try {
    var fm = await client.GetFileManifestAsync(m.Files.FileManifestUrl, m.Files.Format);
    var patch = new PatchService();
    var cache = HashCache.Load(Path.Combine(dir,"cache.json"));
    var plan = await patch.PlanAsync(dir,fm,cache);
    if (plan.Single().Path != "bespin-lab/check.txt") throw new Exception("Unexpected patch");
    await patch.ExecuteAsync(dir,m.Files.BaseUrl,plan,cache);
    if ((await patch.PlanAsync(dir,fm,cache,true)).Count != 0) throw new Exception("Repeat patch");
    File.WriteAllText(Path.Combine(dir,"bespin-lab","check.txt"), "damaged");
    var repair = await patch.PlanAsync(dir,fm,cache,true);
    if (repair.Count != 1) throw new Exception("Repair not detected");
    await patch.ExecuteAsync(dir,m.Files.BaseUrl,repair,cache);
    LoginConfigWriter.Apply(dir,m);
    var cfg = File.ReadAllText(Path.Combine(dir,"login.cfg"));
    if (!cfg.Contains($"loginServerAddress0={m.Login.Host}") || !cfg.Contains($"loginServerPort0={m.Login.Port}"))
        throw new Exception("Bad login.cfg");
    // Run only our own local test assembly, never an executable from the manifest.
    if (m.Client.Executable != "BespinProbe.exe") throw new Exception("Unexpected executable");
    foreach (var name in new[]{"Smoke.dll","Smoke.deps.json","Smoke.runtimeconfig.json","SwgLaunchpad.Core.dll"})
        File.Copy(Path.Combine(AppContext.BaseDirectory,name),Path.Combine(dir,name));
    var exe = Path.Combine(dir,m.Client.Executable);
    File.Copy(Path.Combine(AppContext.BaseDirectory,OperatingSystem.IsWindows()?"Smoke.exe":"Smoke"),exe);
    m.Client.Arguments = $"--check-launch {m.Login.Port}";
    using var probe = new LaunchService().Launch(m.ServerId, dir, m);
    if (!probe.WaitForExit(15000) || probe.ExitCode != 0) throw new Exception("Launch failed");
    Console.WriteLine($"PASS registry, registration URL, login probe, accounts ({online}), Core3 port characters ({fromPort}), patch, no-op, repair, login.cfg, process launch");
    return 0;
} finally { Directory.Delete(dir,true); }
