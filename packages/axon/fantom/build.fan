// Original OBA packaging build, MIT. Numerical bodies remain in aceiot.oba.
using build
class Build : BuildPod
{
  new make()
  {
    podName = "aceiotOba"
    summary = "Binding and packaging for the original OBA Axon library"
    version = Version("0.1.0")
    depends = ["sys 1.0", "util 1.0", "xeto 4.0.7", "haystack 4.0.7",
               "axon 4.0.7", "hx 4.0.7", "hxm 4.0.7", "axonsh 4.0.7"]
    meta = ["org.name":"ACE-IoT Solutions", "license.name":"MIT AND CC-BY-4.0"]
    srcDirs = [`fan/`, `test/`]
    resDirs = [`res/`]
    outPodDir = (scriptDir + `lib/fan/`).uri
    outDocDir = (scriptDir + `doc/`).uri
    docSrc = true
  }
}
