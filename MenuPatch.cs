using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Security.Cryptography;
using LibOrbisPkg.GP4;
using LibOrbisPkg.PFS;
using LibOrbisPkg.PKG;
using LibOrbisPkgTests;
public static class MenuPatch {
    const string Id="UB1015-CUSA55994_00-0794935711060937";
    static void Require(bool ok,string label) {
        if (!ok) throw new InvalidDataException(label);
    }
    static string Digest(string f) {
        using var stream=File.OpenRead(f);
        return Convert.ToHexString(SHA256.HashData(stream)).ToLowerInvariant();
    }
    static void Add(FSDir root,string path,string src) {
        var parent=root;
        var seq=path.Split('/');
        foreach(var name in seq.SkipLast(1)) {
            var sub=parent.Dirs.SingleOrDefault(x=>x.name==name);
            if(sub==null) {
                sub=new FSDir { name=name,Parent=parent };
                parent.Dirs.Add(sub);
            }
            parent=sub;
        }
        parent.Files.Add(new FSFile(src) {name=seq.Last(),Parent=parent});
    }
    public static void Build(string dir) {
        var input=Path.Combine(dir,"selector");
        var header=Path.Combine(input,"EN.bin");
        var output=Path.Combine(dir,"patch.pkg");
        var translated=Path.Combine(dir,"translated");
        var module=Path.Combine(translated,"Modules","Il2CppUserAssemblies.prx");
        Require(!File.Exists(output),"File exists");
        Require(Digest(header)=="952f1e02f83d597206da07cf4e9a4593973287a85e17b9622c59f1b5800b9b15","EN header");
        Require(Digest(module)=="7030e0d275f1647a937fcd37ee1a6c3b0b98ee41dbea2c95da733fb28990a48a","Locale module");
        var atlas=Path.Combine(translated,"sharedassets3.assets");
        Require(Digest(atlas)=="67f5a65bcf0dce7d50dc6d27166411dfe0b27220ed32fa9f6f4e4e068d7ad89f","Compass resource");
        var app=PatchBase.Read(header);
        Require(app.CheckCanPatch(Id)==null, "Wrong application");
        var files=new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach(var f in new[]{"level2","level3","level4","level5","level6","level7","level8","level9"})
            files.Add("Media/"+f,Path.Combine(input,"Media",f));
        files.Add("Media/sharedassets3.assets",atlas);
        files.Add("Media/Modules/Il2CppUserAssemblies.prx",module);
        files.Add("sce_sys/param.sfo",Path.Combine(input,"sce_sys","param.sfo"));
        files.Add("sce_sys/changeinfo/changeinfo.xml",Path.Combine(dir,"changeinfo.xml"));
        var root=new FSDir();
        foreach(var f in files)Add(root,f.Key,f.Value);
        var ts=DateTime.UtcNow;
        var props=TestHelper.MakeProperties(ContentId:Id,VolumeType:VolumeType.pkg_ps4_patch,RootDir:root,CreationDate:ts,TimeStamp:ts);
        props.BasePackage=header;
        new PkgBuilder(props).Write(output,m=>Console.WriteLine(m));
        using(var fd=File.OpenRead(output)){
            var pkg=new PkgReader(fd).ReadPkg();
            var checks=new PkgValidator(pkg,app).Validate(fd).ToList();
            foreach(var r in checks.Where(x=>x.Item2!=PkgValidator.ValidationResult.Ok)) Console.WriteLine(r.Item1.Name+" "+r.Item2);
            Require(checks.Count>=31 && checks.All(x=>x.Item2==PkgValidator.ValidationResult.Ok),"Validation");
            Console.WriteLine("Checks OK "+checks.Count);
        }
        TestHelper.OpenPkgFilesystem(output,fs=>{
            var seen=new HashSet<string>();
            var buf=new byte[65536];
            foreach(var entry in fs.GetURoot().GetAllFiles()) {
                var name=entry.FullName.TrimStart('/');
                if(name.StartsWith("uroot/")) name=name.Substring(6);
                Require(files.ContainsKey(name) && seen.Add(name),"Unexpected "+name);
                Require(new FileInfo(files[name]).Length==entry.size,"Length "+name);
                using var sha=IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
                using(var stream=entry.GetView()) {
                    for(long i=0;i<entry.size;i+=buf.Length) {
                        int n=(int)Math.Min(buf.Length,entry.size-i);
                        stream.Read(i,buf,0,n);
                        sha.AppendData(buf,0,n);
                    }
                }
                Require(Convert.ToHexString(sha.GetHashAndReset()).ToLowerInvariant()==Digest(files[name]),name);
            }
            Require(seen.Count(n=>n.StartsWith("Media/"))==10,"Missing assets");
        });
        Console.WriteLine("Result "+new FileInfo(output).Length+" "+Digest(output));
    }
}
