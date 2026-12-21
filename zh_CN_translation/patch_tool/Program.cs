using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using Mono.Cecil;
using Mono.Cecil.Cil;

// SoloStone 中文补丁工具（Mono.Cecil）
//   dump  <dll> <out.json> [resourceDir]
//   patch <official.dll> <out.dll> <patch_spec.json> <data_zh_dir>
class Program
{
    static void CollectTypes(IEnumerable<TypeDefinition> types, List<TypeDefinition> acc)
    {
        foreach (var t in types)
        {
            acc.Add(t);
            if (t.HasNestedTypes) CollectTypes(t.NestedTypes, acc);
        }
    }

    // 与 dump 模式完全一致的遍历顺序：只计含有 ldstr 的方法
    static List<MethodDefinition> EnumerateMethods(ModuleDefinition module)
    {
        var types = new List<TypeDefinition>();
        CollectTypes(module.Types, types);
        var result = new List<MethodDefinition>();
        foreach (var t in types)
            foreach (var m in t.Methods)
            {
                if (!m.HasBody) continue;
                bool any = false;
                foreach (var ins in m.Body.Instructions)
                    if (ins.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && ins.Operand is string s && s.Length > 0)
                    { any = true; break; }
                if (any) result.Add(m);
            }
        return result;
    }

    static int Main(string[] args)
    {
        if (args.Length == 0) { Usage(); return 2; }
        try
        {
            if (args[0] == "dump") return Dump(args);
            if (args[0] == "patch") return Patch(args);
            if (args[0] == "verify") return Verify(args);
            if (args[0] == "il") return DumpIl(args);
            if (args[0] == "ilmi") return DumpIlByIndex(args);
            if (args[0] == "xref") return Xref(args);
            if (args[0] == "zhret") return ZhRet(args);
            if (args[0] == "zhcall") return ZhCall(args);
            if (args[0] == "zhmark") return ZhMark(args);
            if (args[0] == "zhlink") return ZhLink(args);
            if (args[0] == "res") return ReplaceResource(args);
            if (args[0] == "classzh") return ClassZh(args);
            if (args[0] == "zhcap") return ZhCapital(args);
            Usage(); return 2;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("ERROR: " + ex);
            return 1;
        }
    }

    static void Usage()
    {
        Console.Error.WriteLine("usage:");
        Console.Error.WriteLine("  dump   <dll> <out.json> [resourceDir]");
        Console.Error.WriteLine("  patch  <official.dll> <out.dll> <patch_spec.json> <data_zh_dir> [refDir ...]");
        Console.Error.WriteLine("  verify <official.dll> <patched.dll>");
        Console.Error.WriteLine("  il     <dll> <typeFullName> <methodName> [overloadIndex]");
        Console.Error.WriteLine("  ilmi   <dll> <methodIndex>   (与 dump/patch_spec 的编号一致)");
        Console.Error.WriteLine("  xref   <dll> <方法名子串>    查哪些方法调用了目标方法（显示文案安全性审计）");
        Console.Error.WriteLine("  zhret  <dll> <out.dll> <spec.json> [refDir...]  在指定方法的 ret 前插入字符串显示映射");
        Console.Error.WriteLine("  res    <dll> <out.dll> <resourceName> <file> [refDir...]");
        Console.Error.WriteLine("  zhcall <dll> <out.dll> <spec.json> [refDir...]  在 String.Concat 后插入显示文案替换");
        Console.Error.WriteLine("  zhmark <dll> <out.dll> [refDir...]  水印可选隐藏（标记文件检查，结果静态缓存）");
        Console.Error.WriteLine("  zhlink <dll> <out.dll>  启动器 freeNotice 的 QQ 群号加可点击链接（patch 之后运行）");
        Console.Error.WriteLine("  classzh <dll> <out.dll> [refDir...]  DeckStatsText.ClassName 职业名中文映射");
        Console.Error.WriteLine("  zhcap  <dll> <out.dll> <capital_zh.json> [refDir...]  RecipeLibrary.Capital 中文映射");
        Console.Error.WriteLine("  verify <official.dll> <patched.dll> [--skip-il]  逐方法 IL 比对（白名单见源码）");
    }

    // 反汇编单个方法，按 ldstr 出现顺序编号，便于确认某个字符串是显示文案还是逻辑比较键。
    static int DumpIl(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        int strIndex = 0;
        int found = 0;
        foreach (var type in asm.MainModule.Types)
        {
            if (type.Name != args[2] && type.FullName != args[2]) continue;
            foreach (var method in type.Methods)
            {
                if (method.Name != args[3] || !method.HasBody) continue;
                if (args.Length > 4 && found++ != int.Parse(args[4])) continue;
                Console.WriteLine("== " + type.FullName + "." + method.Name);
                foreach (var ins in method.Body.Instructions)
                {
                    string op = ins.OpCode.ToString();
                    string extra = "";
                    if (ins.Operand is string s) { extra = " \"" + s + "\""; if (op == "ldstr" && s.Length > 0) { extra += "   <ldstr #" + strIndex + ">"; strIndex++; } }
                    else if (ins.Operand != null) extra = " " + ins.Operand;
                    Console.WriteLine("  " + ins.Offset.ToString("X4") + "  " + op + extra);
                }
                return 0;
            }
        }
        Console.Error.WriteLine("method not found");
        return 1;
    }

    // 严格校验：逐方法比对 opcode 序列与操作数（ldstr 操作数允许不同），
    // 白名单：DeckStatsText.ClassName / RecipeLibrary.Capital 整方法放行（classzh/zhcap 重写）；
    // zhret/zhcall 插入的 Replace 链（ldstr,ldstr,callvirt String.Replace）跳过比对；
    // NativeBrandLabel.Draw 的 zhmark 前缀与新增缓存字段放行；
    // zhlink 的 QQ 群链接插入（仅 LauncherForm ctor 与其 LinkClicked 处理器两个方法）放行；
    // 资源比对名称+内容哈希，数据资源（ResourceMap）与 facts 资源允许内容不同。
    // --skip-il 为快速模式：只比结构计数。
    static int Verify(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        bool skipIl = args.Any(x => x == "--skip-il");
        var a = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        var b = AssemblyDefinition.ReadAssembly(args[2], new ReaderParameters { InMemory = true });
        int errors = 0;
        void Err(string msg) { if (errors < 40) Console.WriteLine("  MISMATCH " + msg); errors++; }
        void Check(string what, long x, long y)
        {
            if (x != y) Err($"{what}: {x} vs {y}");
            else Console.WriteLine($"  OK {what}: {x}");
        }

        var ma = EnumerateTypes(a.MainModule);
        var mb = EnumerateTypes(b.MainModule);
        Check("类型数", ma.Count, mb.Count);
        var attrsA = string.Join("|", a.CustomAttributes.Select(x => x.AttributeType.FullName).OrderBy(x => x));
        var attrsB = string.Join("|", b.CustomAttributes.Select(x => x.AttributeType.FullName).OrderBy(x => x));
        if (attrsA != attrsB) Err("程序集特性名称"); else Console.WriteLine("  OK 程序集特性");
        Check("程序集引用数", a.MainModule.AssemblyReferences.Count, b.MainModule.AssemblyReferences.Count);

        // 字段：逐类型比对名称集合，NativeBrandLabel 允许 zhmark 新增的两个缓存字段
        for (int i = 0; i < Math.Min(ma.Count, mb.Count); i++)
        {
            if (ma[i].FullName != mb[i].FullName) { Err("类型名 " + ma[i].FullName + " vs " + mb[i].FullName); break; }
            var fa = ma[i].Fields.Select(f => f.Name).ToList();
            var fb = mb[i].Fields.Select(f => f.Name).ToList();
            if (ma[i].FullName == "NativeBrandLabel")
                fb = fb.Where(n => n != "zhWatermarkChecked" && n != "zhWatermarkHidden").ToList();
            if (!fa.SequenceEqual(fb)) Err($"字段 {ma[i].FullName}: [{string.Join(",", fa)}] vs [{string.Join(",", fb)}]");
        }
        Console.WriteLine("  OK 字段逐类型比对（NativeBrandLabel 缓存字段白名单）");

        var allA = EnumerateAllMethods(a.MainModule);
        var allB = EnumerateAllMethods(b.MainModule);
        Check("方法总数", allA.Count, allB.Count);

        if (skipIl)
        {
            Console.WriteLine("  SKIP 逐方法 IL 比对（--skip-il 快速模式）");
        }
        else
        {
            var wholeWhitelist = new HashSet<string> {
                "System.String DeckStatsText::ClassName(System.String)",
                "System.String RecipeLibrary::Capital(System.String)",
            };
            int compared = 0, whitelisted = 0;
            for (int i = 0; i < Math.Min(allA.Count, allB.Count); i++)
            {
                var x = allA[i]; var y = allB[i];
                if (x.FullName != y.FullName) { Err("方法名 " + x.FullName + " vs " + y.FullName); break; }
                if (wholeWhitelist.Contains(x.FullName)) { whitelisted++; continue; }
                if (x.HasBody != y.HasBody) { Err("方法体有无 " + x.FullName); continue; }
                if (!x.HasBody) continue;
                compared++;
                CompareMethod(x, y, Err);
            }
            Console.WriteLine($"  OK 逐方法 IL 比对 {compared} 个（整方法白名单 {whitelisted} 个）");
        }

        // 资源：名称集合 + 内容哈希（数据/facts 白名单允许不同）
        var ra = a.MainModule.Resources.ToDictionary(r => r.Name, r => r);
        var rb = b.MainModule.Resources.ToDictionary(r => r.Name, r => r);
        if (!ra.Keys.OrderBy(k => k).SequenceEqual(rb.Keys.OrderBy(k => k))) Err("资源名称集合");
        else
        {
            int diffAllowed = 0;
            foreach (var name in ra.Keys)
            {
                var da = (ra[name] as EmbeddedResource)?.GetResourceData() ?? Array.Empty<byte>();
                var db = (rb[name] as EmbeddedResource)?.GetResourceData() ?? Array.Empty<byte>();
                if (da.SequenceEqual(db)) continue;
                if (ResourceMap.ContainsKey(name) || name.Contains(".Facts.")) { diffAllowed++; continue; }
                Err("资源内容 " + name);
            }
            Console.WriteLine($"  OK 资源 {ra.Count} 个（白名单内容差异 {diffAllowed} 个）");
        }

        Console.WriteLine(errors == 0
            ? "VERIFY PASS: 除白名单改动（字符串/数据资源/ClassName/Capital/Replace 链/水印检查/QQ 群链接）外与官方一致"
            : $"VERIFY FAIL: {errors} 处不一致");
        return errors == 0 ? 0 : 1;
    }

    // 过滤掉 zhret/zhcall 插入的 Replace 链与 zhmark 前缀，返回保留指令及原下标->过滤下标映射
    static (List<Instruction> Kept, Dictionary<Instruction, int> Index) FilterInserted(MethodDefinition m)
    {
        var ins = m.Body.Instructions.ToList();
        var drop = new HashSet<Instruction>();
        // zhmark 前缀：NativeBrandLabel.Draw 开头到「brfalse 原首指令; ret」为止
        if (m.DeclaringType.FullName == "NativeBrandLabel" && m.Name == "Draw")
        {
            for (int i = 0; i + 1 < ins.Count; i++)
            {
                if (ins[i].OpCode.Code == Code.Brfalse && ins[i + 1].OpCode.Code == Code.Ret
                    && ins[i].Operand is Instruction tgt && tgt == ins[i + 2])
                {
                    for (int j = 0; j <= i + 1; j++) drop.Add(ins[j]);
                    break;
                }
            }
        }
        // zhlink：仅限启动器两个目标方法的 QQ 群链接插入序列，形态严格匹配才过滤。
        // ctor 里 set_LinkArea 之后插入的 Links.Add(起始, 9, QQ 链接)（栈净零）：
        //   dup; callvirt LinkLabel::get_Links; ldc.i4 <群号起始>; ldc.i4 9; ldstr <QQ 链接>;
        //   callvirt LinkLabel/LinkCollection::Add; pop
        if (m.FullName == "System.Void SoloStone.LauncherForm::.ctor(SoloStone.WindowsLauncherOps,System.Boolean)")
        {
            for (int i = 0; i + 6 < ins.Count; i++)
            {
                if (ins[i].OpCode.Code == Code.Dup
                    && ins[i + 1].OpCode.Code == Code.Callvirt
                    && ins[i + 1].Operand is MethodReference gl && gl.Name == "get_Links"
                    && gl.DeclaringType.FullName == "System.Windows.Forms.LinkLabel"
                    && ins[i + 2].Operand is int linkStart && linkStart > 0
                    && ins[i + 3].Operand is int linkLen && linkLen == 9
                    && ins[i + 4].OpCode.Code == Code.Ldstr
                    && (string)ins[i + 4].Operand == "https://qm.qq.com/q/5mVJo15FuM"
                    && ins[i + 5].OpCode.Code == Code.Callvirt
                    && ins[i + 5].Operand is MethodReference add && add.Name == "Add"
                    && add.DeclaringType.FullName == "System.Windows.Forms.LinkLabel/LinkCollection"
                    && ins[i + 6].OpCode.Code == Code.Pop)
                {
                    for (int j = i; j <= i + 6; j++) drop.Add(ins[j]);
                    break;
                }
            }
        }
        // LinkClicked 处理器开头插入的 LinkData 分发（原 ldstr GitHub 链接保留为 kept）：
        //   ldarg.2; callvirt get_Link; callvirt get_LinkData; dup; brtrue; pop; <ldstr GitHub>; castclass string
        if (m.FullName == "System.Void SoloStone.LauncherForm::<.ctor>b__58_1(System.Object,System.Windows.Forms.LinkLabelLinkClickedEventArgs)")
        {
            for (int i = 0; i + 7 < ins.Count; i++)
            {
                if (ins[i].OpCode.Code == Code.Ldarg_2
                    && ins[i + 1].OpCode.Code == Code.Callvirt
                    && ins[i + 1].Operand is MethodReference g1 && g1.Name == "get_Link"
                    && ins[i + 2].OpCode.Code == Code.Callvirt
                    && ins[i + 2].Operand is MethodReference g2 && g2.Name == "get_LinkData"
                    && ins[i + 3].OpCode.Code == Code.Dup
                    && ins[i + 4].OpCode.Code == Code.Brtrue
                    && ins[i + 5].OpCode.Code == Code.Pop
                    && ins[i + 6].OpCode.Code == Code.Ldstr
                    && ins[i + 7].OpCode.Code == Code.Castclass
                    && ins[i + 7].Operand is TypeReference ct && ct.FullName == "System.String")
                {
                    foreach (var j in new[] { i, i + 1, i + 2, i + 3, i + 4, i + 5, i + 7 }) drop.Add(ins[j]);
                    break;
                }
            }
        }
        // Replace 链：ldstr, ldstr, callvirt System.String::Replace
        for (int i = 0; i + 2 < ins.Count; i++)
        {
            if (ins[i].OpCode.Code == Code.Ldstr && ins[i + 1].OpCode.Code == Code.Ldstr
                && (ins[i + 2].OpCode.Code == Code.Callvirt || ins[i + 2].OpCode.Code == Code.Call)
                && ins[i + 2].Operand is MethodReference mr && mr.Name == "Replace"
                && mr.DeclaringType.FullName == "System.String")
            {
                drop.Add(ins[i]); drop.Add(ins[i + 1]); drop.Add(ins[i + 2]);
                i += 2;
            }
        }
        var kept = ins.Where(x => !drop.Contains(x)).ToList();
        var index = new Dictionary<Instruction, int>();
        for (int i = 0; i < kept.Count; i++) index[kept[i]] = i;
        return (kept, index);
    }

    static string OperandKey(Instruction ins, Dictionary<Instruction, int> index)
    {
        switch (ins.Operand)
        {
            case null: return "";
            case string _: return "<ldstr>"; // 字符串操作数允许不同（汉化替换）
            case Instruction tgt: return "->" + (index.TryGetValue(tgt, out var ti) ? ti.ToString() : "?");
            case Instruction[] tgts: return "->[" + string.Join(",", tgts.Select(t2 => index.TryGetValue(t2, out var ti2) ? ti2.ToString() : "?")) + "]";
            case MethodReference mr: return mr.FullName;
            case FieldReference fr: return fr.FullName;
            case TypeReference tr: return tr.FullName;
            case VariableDefinition vd: return "V_" + vd.Index;
            case ParameterDefinition pd: return "P_" + pd.Index;
            default: return ins.Operand.ToString();
        }
    }

    static void CompareMethod(MethodDefinition x, MethodDefinition y, Action<string> err)
    {
        var (ka, ia) = FilterInserted(x);
        var (kb, ib) = FilterInserted(y);
        // 短跳转展开后 opcode 形态不同（br.s -> br），归一化比较
        string Norm(OpCode op) => op.Code.ToString().Replace("_S", "").Replace("_Short", "");
        if (ka.Count != kb.Count)
        {
            err($"指令数 {x.FullName}: {ka.Count} vs {kb.Count}（过滤插入链后）");
            return;
        }
        for (int i = 0; i < ka.Count; i++)
        {
            if (Norm(ka[i].OpCode) != Norm(kb[i].OpCode) || OperandKey(ka[i], ia) != OperandKey(kb[i], ib))
            {
                err($"IL {x.FullName} #{i}: {ka[i].OpCode} {OperandKey(ka[i], ia)} vs {kb[i].OpCode} {OperandKey(kb[i], ib)}");
                return;
            }
        }
        if (x.Body.Variables.Count != y.Body.Variables.Count)
            err($"局部变量数 {x.FullName}: {x.Body.Variables.Count} vs {y.Body.Variables.Count}");
        // 异常处理：Draw 允许 zhmark 新增的一个 catch（排在最前）
        var ha = x.Body.ExceptionHandlers.ToList();
        var hb = y.Body.ExceptionHandlers.ToList();
        if (x.DeclaringType.FullName == "NativeBrandLabel" && x.Name == "Draw" && hb.Count == ha.Count + 1)
            hb = hb.Skip(1).ToList();
        if (ha.Count != hb.Count) { err($"异常块数 {x.FullName}: {ha.Count} vs {hb.Count}"); return; }
        for (int i = 0; i < ha.Count; i++)
        {
            // EH 边界落在被过滤的插入链上时（如 zhlink 把 try 起点前移到分发前缀），
            // 归一化到其后第一条保留指令再比对
            int IdxOf(Instruction ins, Dictionary<Instruction, int> idx)
            {
                for (var c = ins; c != null; c = c.Next)
                    if (idx.TryGetValue(c, out var v)) return v;
                return -1;
            }
            string Key(ExceptionHandler h, Dictionary<Instruction, int> idx) =>
                h.HandlerType + "|" + (h.CatchType?.FullName ?? "") + "|"
                + IdxOf(h.TryStart, idx) + "," + IdxOf(h.TryEnd, idx) + ","
                + IdxOf(h.HandlerStart, idx) + "," + IdxOf(h.HandlerEnd, idx);
            if (Key(ha[i], ia) != Key(hb[i], ib)) err($"异常块 {x.FullName} #{i}");
        }
    }

    static List<TypeDefinition> EnumerateTypes(ModuleDefinition module)
    {
        var acc = new List<TypeDefinition>();
        CollectTypes(module.Types, acc);
        return acc;
    }

    static List<MethodDefinition> EnumerateAllMethods(ModuleDefinition module)
    {
        var result = new List<MethodDefinition>();
        foreach (var t in EnumerateTypes(module)) result.AddRange(t.Methods);
        return result;
    }

    // 按 dump / patch_spec 的方法下标直接反汇编，避免同名重载混淆。
    static int DumpIlByIndex(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        var methods = EnumerateMethods(asm.MainModule);
        int mi = int.Parse(args[2]);
        if (mi < 0 || mi >= methods.Count) { Console.Error.WriteLine("index out of range: " + mi + "/" + methods.Count); return 1; }
        var method = methods[mi];
        Console.WriteLine("== [" + mi + "] " + method.FullName);
        int strIndex = 0;
        foreach (var ins in method.Body.Instructions)
        {
            string op = ins.OpCode.ToString();
            string extra = "";
            if (ins.Operand is string s)
            {
                extra = " \"" + s + "\"";
                if (op == "ldstr" && s.Length > 0) { extra += "   <ldstr #" + strIndex + ">"; strIndex++; }
            }
            else if (ins.Operand != null) extra = " " + ins.Operand;
            Console.WriteLine("  " + ins.Offset.ToString("X4") + "  " + op + extra);
        }
        return 0;
    }

    static int Dump(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string dll = args[1], outJson = args[2];
        string resDir = args.Length > 3 ? args[3] : null;

        var asm = AssemblyDefinition.ReadAssembly(dll, new ReaderParameters { InMemory = true });
        var module = asm.MainModule;
        var types = new List<TypeDefinition>();
        CollectTypes(module.Types, types);

        var methods = new List<object>();
        int totalStr = 0;
        foreach (var t in types)
        {
            foreach (var m in t.Methods)
            {
                if (!m.HasBody) continue;
                var strs = new List<string>();
                foreach (var ins in m.Body.Instructions)
                {
                    if (ins.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && ins.Operand is string s && s.Length > 0)
                        strs.Add(s);
                }
                if (strs.Count == 0) continue;
                totalStr += strs.Count;
                methods.Add(new { type = t.FullName, name = m.Name, full = m.FullName, strs });
            }
        }

        var resources = new List<object>();
        if (resDir != null) Directory.CreateDirectory(resDir);
        foreach (var r in module.Resources)
        {
            var er = r as EmbeddedResource;
            byte[] data = er?.GetResourceData() ?? Array.Empty<byte>();
            resources.Add(new { name = r.Name, type = r.ResourceType.ToString(), size = data.Length });
            if (er != null && resDir != null)
            {
                string safe = r.Name.Replace('/', '_').Replace('\\', '_');
                File.WriteAllBytes(Path.Combine(resDir, safe), data);
            }
        }

        var doc = new { assembly = asm.Name.FullName, methodCount = methods.Count, totalStr, methods, resources };
        File.WriteAllText(outJson, JsonSerializer.Serialize(doc, new JsonSerializerOptions { WriteIndented = false }), new UTF8Encoding(false));
        Console.WriteLine($"dll={Path.GetFileName(dll)} types={types.Count} methods={methods.Count} ldstr={totalStr} resources={resources.Count}");
        return 0;
    }

    static readonly Dictionary<string, string> ResourceMap = new Dictionary<string, string>
    {
        ["SoloStone.Shop.catalog-v1.json"] = "shop/catalog-v1.json",
        ["SoloStone.Shop.recipes-v1.json"] = "shop/recipes-v1.json",
        ["SoloStone.Npc.decks-v1.json"] = "npc/decks-v1.json",
        ["SoloStone.Npc.personalities-v1.json"] = "npc/personalities-v1.json",
        ["SoloStone.Npc.notables-v1.json"] = "npc/notables-v1.json",
        ["SoloStone.Npc.classic-decks-v1.json"] = "npc/classic-decks-v1.json",
        ["SoloStone.Npc.wild-decks-v1.json"] = "npc/wild-decks-v1.json",
        ["SoloStone.Runs.dalaran-heist-v1.json"] = "runs/dalaran-heist-v1.json",
        ["SoloStone.Runs.tombs-of-terror-v1.json"] = "runs/tombs-of-terror-v1.json",
        ["SoloStone.Runs.loe-revival-v1.json"] = "runs/loe-revival-v1.json",
        ["SoloStone.Coop.nefarian-rises-v1.json"] = "runs/nefarian-rises-v1.json",
        ["SoloStone.Tombs.loot-bundles.json"] = "runs/tombs-loot-bundles.json",
        ["SoloStone.Tombs.boss-decks.json"] = "runs/tombs-boss-decks.json",
    };

    // zhret <dll> <out.dll> <spec.json> [refDir...]
    // 在指定方法的每个 ret 前插入一段「字符串替换」：把运行时拼出来的英文显示值换成中文。
    // 只改返回给 UI 的文本，不改方法内部的比较键、字段值或存档数据。
    // spec.json: { "targets": [ { "type": "LocalLadderMilestones", "method": "DisplayName",
    //              "pairs": [["Bronze", "青铜"], ...] } ] }

    // 插入指令前把短跳转展开成长跳转：插入量大时 br.s 等 ±127 字节偏移会溢出，
    // Cecil 写回不自动展开，跳错位置会让方法行为损坏（v2.1 zhcall 功绩页故障根源）。
    static void ExpandShortBranches(MethodDefinition method)
    {
        var map = new Dictionary<Code, OpCode>
        {
            { Code.Br_S, OpCodes.Br }, { Code.Brtrue_S, OpCodes.Brtrue }, { Code.Brfalse_S, OpCodes.Brfalse },
            { Code.Beq_S, OpCodes.Beq }, { Code.Bne_Un_S, OpCodes.Bne_Un },
            { Code.Bge_S, OpCodes.Bge }, { Code.Bge_Un_S, OpCodes.Bge_Un },
            { Code.Bgt_S, OpCodes.Bgt }, { Code.Bgt_Un_S, OpCodes.Bgt_Un },
            { Code.Ble_S, OpCodes.Ble }, { Code.Ble_Un_S, OpCodes.Ble_Un },
            { Code.Blt_S, OpCodes.Blt }, { Code.Blt_Un_S, OpCodes.Blt_Un },
            { Code.Leave_S, OpCodes.Leave },
        };
        foreach (var ins in method.Body.Instructions)
            if (map.TryGetValue(ins.OpCode.Code, out var op)) ins.OpCode = op;
        method.Body.MaxStackSize += 2;
    }


    // 插入类改动的安全断言：插入点落在 try/handler 范围内时，插入指令的异常语义会偏移
    // （如 TierRewardText 带异常处理，但 ret 在范围外，安全）。逐插入点检查范围，直接报错让人确认。
    static void AssertInsertable(MethodDefinition method, IEnumerable<Instruction> points, string ctx)
    {
        if (!method.Body.HasExceptionHandlers) return;
        var ins = method.Body.Instructions.ToList();
        int Idx(Instruction i) => i == null ? ins.Count : ins.IndexOf(i);
        foreach (var pt in points)
        {
            int pi = Idx(pt);
            foreach (var h in method.Body.ExceptionHandlers)
            {
                // try 内插入本身安全（新指令随 TryEnd 指针自然纳入 try 范围，Replace 不抛异常）；
                // 危险的是插入点紧贴 TryEnd/HandlerEnd 边界：链会落到范围外或偏移边界语义。
                bool atBoundary = pi == Idx(h.TryEnd) - 1 || pi == Idx(h.HandlerEnd) - 1;
                bool inHandler = pi >= Idx(h.HandlerStart) && pi < Idx(h.HandlerEnd);
                if (atBoundary || inHandler)
                    throw new InvalidOperationException(ctx + ": 插入点位于异常处理范围内，拒绝插入: " + method.FullName);
            }
        }
    }

    static int ZhRet(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        string src = args[1], outDll = args[2], specPath = args[3];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir, Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 4; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var stringType = module.TypeSystem.String;

        // string.Replace(string, string) 的实例方法引用（用模块自身的 String 类型，不加程序集引用）
        var replace = new MethodReference("Replace", stringType, stringType) { HasThis = true };
        replace.Parameters.Add(new ParameterDefinition(stringType));
        replace.Parameters.Add(new ParameterDefinition(stringType));

        using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
        int nMethod = 0, nPair = 0;
        foreach (var t in doc.RootElement.GetProperty("targets").EnumerateArray())
        {
            string typeName = t.GetProperty("type").GetString();
            string methodName = t.GetProperty("method").GetString();
            var type = module.GetType(typeName) ?? throw new InvalidOperationException("type not found: " + typeName);
            var method = type.Methods.FirstOrDefault(m => m.Name == methodName && m.ReturnType.FullName == "System.String" && m.HasBody)
                ?? throw new InvalidOperationException("method not found: " + typeName + "." + methodName);
            var pairs = new List<(string, string)>();
            foreach (var p in t.GetProperty("pairs").EnumerateArray())
                pairs.Add((p[0].GetString(), p[1].GetString()));

            // ret 若是分支目标，跳过去的路径会绕过插入的 Replace；返回 null 时 Replace 会空引用
            var branchTargets = new HashSet<Instruction>(method.Body.Instructions
                .Select(i => i.Operand as Instruction).Where(x => x != null));
            var insList = method.Body.Instructions.ToList();
            for (int ii = 0; ii < insList.Count; ii++)
            {
                if (insList[ii].OpCode.Code != Code.Ret) continue;
                if (branchTargets.Contains(insList[ii]))
                    throw new InvalidOperationException("zhret: ret 是分支目标，拒绝插入: " + method.FullName);
                if (ii > 0 && insList[ii - 1].OpCode.Code == Code.Ldnull)
                    throw new InvalidOperationException("zhret: 方法可能返回 null，拒绝插入: " + method.FullName);
            }
            ExpandShortBranches(method);
            var il = method.Body.GetILProcessor();
            // 先把 ret 收集好（插入新指令后再遍历会变）
            var rets = method.Body.Instructions.Where(i => i.OpCode.Code == Code.Ret).ToList();
            AssertInsertable(method, rets, "zhret");
            foreach (var ret in rets)
                foreach (var (en, zh) in pairs)
                {
                    // 栈顶已是待返回的字符串：ldstr en; ldstr zh; callvirt Replace -> 栈顶换成替换后的字符串
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Ldstr, en));
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Ldstr, zh));
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Callvirt, replace));
                    nPair++;
                }
            nMethod++;
            Console.WriteLine($"  {typeName}.{methodName}: {rets.Count} 个 ret × {pairs.Count} 条映射");
        }

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"zhret: {nMethod} 个方法，插入 {nPair} 条替换 -> {outDll}");
        return 0;
    }

    // zhcall <dll> <out.dll> <spec.json> [refDir...]
    // 在指定方法内每次调用 String.Concat 之后插入字符串替换：处理运行时拼接的显示文案
    // （如事迹名 "Dungeon Run: " + 职业名），职业名数组本身是校验键不能直接译。
    // spec.json: { "callTargets": [ { "type": "...", "method": "MoveNext", "pairs": [[en, zh], ...] } ] }
    static int ZhCall(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        string src = args[1], outDll = args[2], specPath = args[3];
        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        var dirs = new List<string> { dllDir };
        for (int i = 4; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);
        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var stringType = module.TypeSystem.String;
        var replace = new MethodReference("Replace", stringType, stringType) { HasThis = true };
        replace.Parameters.Add(new ParameterDefinition(stringType));
        replace.Parameters.Add(new ParameterDefinition(stringType));
        using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
        int nMethod = 0, nPair = 0;
        foreach (var t in doc.RootElement.GetProperty("callTargets").EnumerateArray())
        {
            string typeName = t.GetProperty("type").GetString();
            string methodName = t.GetProperty("method").GetString();
            var type = module.GetType(typeName) ?? throw new InvalidOperationException("type not found: " + typeName);
            var method = type.Methods.FirstOrDefault(m => m.Name == methodName && m.HasBody)
                ?? throw new InvalidOperationException("method not found: " + typeName + "." + methodName);
            var pairs = new List<(string, string)>();
            foreach (var pr in t.GetProperty("pairs").EnumerateArray())
                pairs.Add((pr[0].GetString(), pr[1].GetString()));
            ExpandShortBranches(method);
            var il = method.Body.GetILProcessor();
            var concats = method.Body.Instructions.Where(i =>
                (i.OpCode.Code == Code.Call || i.OpCode.Code == Code.Callvirt) &&
                i.Operand is MethodReference mr && mr.Name == "Concat" &&
                mr.DeclaringType.FullName == "System.String" && mr.ReturnType.FullName == "System.String").ToList();
            if (concats.Count == 0) throw new InvalidOperationException("no String.Concat in " + typeName + "." + methodName);
            AssertInsertable(method, concats, "zhcall");
            foreach (var c in concats)
            {
                var anchor = c;
                foreach (var (en, zh) in pairs)
                {
                    var i1 = Instruction.Create(OpCodes.Ldstr, en);
                    var i2 = Instruction.Create(OpCodes.Ldstr, zh);
                    var i3 = Instruction.Create(OpCodes.Callvirt, replace);
                    il.InsertAfter(anchor, i1); il.InsertAfter(i1, i2); il.InsertAfter(i2, i3);
                    anchor = i3; nPair++;
                }
            }
            nMethod++;
            Console.WriteLine($"  {typeName}.{methodName}: {concats.Count} 个 Concat × {pairs.Count} 条映射");
        }
        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"zhcall: {nMethod} 个方法，插入 {nPair} 条替换 -> {outDll}");
        return 0;
    }


    // zhmark <dll> <out.dll> [refDir...]
    // 水印可选隐藏：NativeBrandLabel.Draw 开头检查标记文件
    // <游戏目录>/BepInEx/config/solostone-hide-watermark.txt，存在则不画水印。
    // 默认无标记文件 = 显示原水印；安装脚本可选创建标记文件。
    // 检查结果静态缓存（Draw 是 IMGUI 回调，一帧多次调用，不能每帧做文件 IO）；
    // 改标记文件后重启游戏生效。整段 try/catch，异常默认显示水印。
    static int ZhMark(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string src = args[1], outDll = args[2];
        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        var dirs = new List<string> { dllDir };
        for (int i = 3; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);
        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var mscorlib = module.AssemblyReferences.First(r => r.Name == "mscorlib");
        TypeReference MkType(string ns, string name) => new TypeReference(ns, name, module, mscorlib);
        var stringType = module.TypeSystem.String;
        var boolType = module.TypeSystem.Boolean;
        var appDomain = MkType("System", "AppDomain");
        var getCurrent = new MethodReference("get_CurrentDomain", appDomain, appDomain);
        var getBase = new MethodReference("get_BaseDirectory", stringType, appDomain) { HasThis = true };
        var pathType = MkType("System.IO", "Path");
        var combine = new MethodReference("Combine", stringType, pathType);
        combine.Parameters.Add(new ParameterDefinition(stringType));
        combine.Parameters.Add(new ParameterDefinition(stringType));
        var fileType = MkType("System.IO", "File");
        var exists = new MethodReference("Exists", boolType, fileType);
        exists.Parameters.Add(new ParameterDefinition(stringType));
        var type = module.GetType("NativeBrandLabel") ?? throw new InvalidOperationException("NativeBrandLabel not found");
        var method = type.Methods.First(m => m.Name == "Draw" && m.HasBody);
        // 静态缓存字段（verify 白名单放行这两个新增字段）
        var checkedField = new FieldDefinition("zhWatermarkChecked",
            FieldAttributes.Private | FieldAttributes.Static, boolType);
        var hiddenField = new FieldDefinition("zhWatermarkHidden",
            FieldAttributes.Private | FieldAttributes.Static, boolType);
        type.Fields.Add(checkedField);
        type.Fields.Add(hiddenField);
        ExpandShortBranches(method);
        var il = method.Body.GetILProcessor();
        var first = method.Body.Instructions[0];
        // if (checked) goto Lcheck;
        // try { hidden = File.Exists(Path.Combine(BaseDirectory, marker)); }
        // catch { hidden = false; }
        // checked = true;
        // Lcheck: if (hidden) return; <原方法体>
        var lcheck = Instruction.Create(OpCodes.Ldsfld, hiddenField);
        var lsetChecked = Instruction.Create(OpCodes.Ldc_I4_1);
        var ltry = Instruction.Create(OpCodes.Call, getCurrent);
        var lcatch = Instruction.Create(OpCodes.Pop);
        var seq = new[]
        {
            Instruction.Create(OpCodes.Ldsfld, checkedField),
            Instruction.Create(OpCodes.Brtrue, lcheck),
            ltry,
            Instruction.Create(OpCodes.Callvirt, getBase),
            Instruction.Create(OpCodes.Ldstr, "BepInEx\\config\\solostone-hide-watermark.txt"),
            Instruction.Create(OpCodes.Call, combine),
            Instruction.Create(OpCodes.Call, exists),
            Instruction.Create(OpCodes.Stsfld, hiddenField),
            Instruction.Create(OpCodes.Leave, lsetChecked),
            lcatch,
            Instruction.Create(OpCodes.Ldc_I4_0),
            Instruction.Create(OpCodes.Stsfld, hiddenField),
            Instruction.Create(OpCodes.Leave, lsetChecked),
            lsetChecked,
            Instruction.Create(OpCodes.Stsfld, checkedField),
            lcheck,
            Instruction.Create(OpCodes.Brfalse, first),
            Instruction.Create(OpCodes.Ret),
        };
        foreach (var ins in seq) il.InsertBefore(first, ins);
        method.Body.ExceptionHandlers.Insert(0, new ExceptionHandler(ExceptionHandlerType.Catch)
        {
            CatchType = MkType("System", "Exception"),
            TryStart = ltry,
            TryEnd = lcatch,
            HandlerStart = lcatch,
            HandlerEnd = lsetChecked,
        });
        if (method.Body.MaxStackSize < 2) method.Body.MaxStackSize = 2;
        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"zhmark: NativeBrandLabel.Draw 已加标记文件检查（静态缓存+try/catch） -> {outDll}");
        return 0;
    }


    // zhlink <dll> <out.dll>
    // 启动器底部 freeNotice 说明句末的 QQ 群号 696678494 做成可点击链接
    // （https://qm.qq.com/q/5mVJo15FuM），作者 GitHub 链接保持原样。
    // 必须在 patch（launcher_zh.json 字符串替换）之后运行：群号起始索引从
    // 程序集里实际的 freeNotice 文本计算并断言，译文改动不会让链接错位。
    // 机制：ctor 里 set_LinkArea 之后（栈顶为 freeNotice）插入
    //   dup; get_Links; ldc <起始>; ldc 9; ldstr <QQ 链接>; Links.Add; pop
    // 给 LinkLabel 加第二个 Link（LinkData=QQ 链接）；LinkClicked 处理器开头
    // 插入 LinkData 分发：有 LinkData 开它（QQ），无则走原 GitHub 逻辑。
    // 处理器原 try/catch（Process.Start 失败弹提示）保持不变；try 起点前移到
    // 分发前缀首条，使分发与 castclass 都在 try 内——从 try 外 brtrue 跳进
    // try 中部是非法 IL，JIT 抛 InvalidProgramException（v3.0.2 实机已踩）。
    static int ZhLink(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string src = args[1], outDll = args[2];
        const string qqNumber = "696678494";
        const string qqUrl = "https://qm.qq.com/q/5mVJo15FuM";
        const string githubUrl = "https://github.com/KeyStarr/SoloStone";
        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true });
        var module = asm.MainModule;
        var type = module.GetType("SoloStone.LauncherForm")
            ?? throw new InvalidOperationException("zhlink: SoloStone.LauncherForm not found");
        var ctor = type.Methods.FirstOrDefault(m => m.Name == ".ctor" && m.HasBody
                && m.Body.Instructions.Any(i => i.Operand is MethodReference mr && mr.Name == "set_LinkArea"))
            ?? throw new InvalidOperationException("zhlink: 含 set_LinkArea 的 LauncherForm ctor not found");
        var handler = type.Methods.FirstOrDefault(m => m.Name == "<.ctor>b__58_1" && m.HasBody)
            ?? throw new InvalidOperationException("zhlink: LinkClicked 处理器 <.ctor>b__58_1 not found");

        // 防重复应用：QQ 链接已存在说明 zhlink 跑过一遍
        foreach (var m in new[] { ctor, handler })
            if (m.Body.Instructions.Any(i => i.OpCode.Code == Code.Ldstr && (string)i.Operand == qqUrl))
                throw new InvalidOperationException("zhlink: QQ 链接已存在，拒绝重复应用: " + m.FullName);

        // 从实际 freeNotice 文本计算群号位置并断言形态
        var noticeIns = ctor.Body.Instructions
            .Where(i => i.OpCode.Code == Code.Ldstr && i.Operand is string s && s.Contains(qqNumber)).ToList();
        if (noticeIns.Count != 1)
            throw new InvalidOperationException($"zhlink: 含群号的 ldstr 应恰有 1 条，实际 {noticeIns.Count}");
        string notice = (string)noticeIns[0].Operand;
        int start = notice.IndexOf(qqNumber, StringComparison.Ordinal);
        if (start <= 0 || notice.LastIndexOf(qqNumber, StringComparison.Ordinal) != start
            || notice.Substring(start, qqNumber.Length) != qqNumber
            || !notice.EndsWith(qqNumber + "。", StringComparison.Ordinal)
            || notice.IndexOf("GitHub", StringComparison.Ordinal) < 0
            || notice.IndexOf("GitHub", StringComparison.Ordinal) > start)
            throw new InvalidOperationException("zhlink: freeNotice 文本形态不符预期: " + notice);

        // set_LinkArea 恰一处，其后紧跟 stfld freeNotice（插入点栈顶为 freeNotice）
        var linkAreaCalls = ctor.Body.Instructions
            .Where(i => i.Operand is MethodReference mr && mr.Name == "set_LinkArea").ToList();
        if (linkAreaCalls.Count != 1)
            throw new InvalidOperationException($"zhlink: set_LinkArea 应恰有 1 处，实际 {linkAreaCalls.Count}");
        var setLinkArea = linkAreaCalls[0];
        var afterSet = setLinkArea.Next;
        if (afterSet == null || afterSet.OpCode.Code != Code.Stfld
            || !(afterSet.Operand is FieldReference fr) || fr.Name != "freeNotice")
            throw new InvalidOperationException("zhlink: set_LinkArea 后不是 stfld freeNotice，形态已变，拒绝插入");
        AssertInsertable(ctor, new[] { setLinkArea }, "zhlink");

        // 处理器形态断言：ldstr GitHub; newobj ProcessStartInfo，且 ldstr 是 try 起点
        var first = handler.Body.Instructions[0];
        if (first.OpCode.Code != Code.Ldstr || (string)first.Operand != githubUrl
            || first.Next == null || first.Next.OpCode.Code != Code.Newobj
            || !(first.Next.Operand is MethodReference psi) || psi.DeclaringType.FullName != "System.Diagnostics.ProcessStartInfo")
            throw new InvalidOperationException("zhlink: LinkClicked 处理器形态已变，拒绝插入");
        if (!handler.Body.HasExceptionHandlers
            || !handler.Body.ExceptionHandlers.Any(h => h.TryStart == first))
            throw new InvalidOperationException("zhlink: 处理器 try 起点不是首条 ldstr，拒绝插入");
        if (handler.IsStatic)
            throw new InvalidOperationException("zhlink: 处理器是静态方法，ldarg.2 前提不成立，拒绝插入");
        if (handler.Parameters.Count != 2
            || handler.Parameters[1].ParameterType.FullName != "System.Windows.Forms.LinkLabelLinkClickedEventArgs")
            throw new InvalidOperationException("zhlink: 处理器参数形态已变，拒绝插入");

        // 类型引用沿用现有 set_LinkArea 引用的作用域，不新增程序集引用
        var linkLabelType = ((MethodReference)setLinkArea.Operand).DeclaringType;
        var scope = linkLabelType.Scope;
        var linkType = new TypeReference("", "Link", module, scope) { DeclaringType = linkLabelType };
        var linkCollectionType = new TypeReference("", "LinkCollection", module, scope) { DeclaringType = linkLabelType };
        var getLinks = new MethodReference("get_Links", linkCollectionType, linkLabelType) { HasThis = true };
        var linksAdd = new MethodReference("Add", linkType, linkCollectionType) { HasThis = true };
        linksAdd.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
        linksAdd.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
        linksAdd.Parameters.Add(new ParameterDefinition(module.TypeSystem.Object));
        var getLink = new MethodReference("get_Link", linkType, handler.Parameters[1].ParameterType) { HasThis = true };
        var getLinkData = new MethodReference("get_LinkData", module.TypeSystem.Object, linkType) { HasThis = true };

        // ctor：set_LinkArea 后插入 Links.Add(start, 9, qqUrl)，栈净零
        ExpandShortBranches(ctor);
        var il = ctor.Body.GetILProcessor();
        var seq = new[]
        {
            Instruction.Create(OpCodes.Dup),
            Instruction.Create(OpCodes.Callvirt, getLinks),
            Instruction.Create(OpCodes.Ldc_I4, start),
            Instruction.Create(OpCodes.Ldc_I4, qqNumber.Length),
            Instruction.Create(OpCodes.Ldstr, qqUrl),
            Instruction.Create(OpCodes.Callvirt, linksAdd),
            Instruction.Create(OpCodes.Pop),
        };
        var anchor = setLinkArea;
        foreach (var ins in seq) { il.InsertAfter(anchor, ins); anchor = ins; }
        ctor.Body.MaxStackSize += 6;

        // 处理器：try 外插入 LinkData 分发，ldstr GitHub 后 castclass 统一成 string
        ExpandShortBranches(handler);
        var hil = handler.Body.GetILProcessor();
        var cast = Instruction.Create(OpCodes.Castclass, module.TypeSystem.String);
        var prefix = new[]
        {
            Instruction.Create(OpCodes.Ldarg_2),
            Instruction.Create(OpCodes.Callvirt, getLink),
            Instruction.Create(OpCodes.Callvirt, getLinkData),
            Instruction.Create(OpCodes.Dup),
            Instruction.Create(OpCodes.Brtrue, cast),
            Instruction.Create(OpCodes.Pop),
        };
        foreach (var ins in prefix) hil.InsertBefore(first, ins);
        hil.InsertAfter(first, cast);
        // try 起点前移到分发前缀：分支目标 cast 在 try 内，分支源也必须在 try 内
        foreach (var eh in handler.Body.ExceptionHandlers)
            if (eh.TryStart == first) eh.TryStart = prefix[0];
        handler.Body.MaxStackSize += 2;

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"zhlink: freeNotice 群号链接已加（起始 {start}，长度 {qqNumber.Length}，{qqUrl}），GitHub 链接保留 -> {outDll}");
        return 0;
    }

    // xref <dll> <方法名子串>：列出所有调用该方法的调用方，用于判断改显示值是否会影响逻辑/存档键。
    static int Xref(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        string needle = args[2];
        int found = 0;
        foreach (var type in EnumerateTypes(asm.MainModule))
            foreach (var m in type.Methods)
            {
                if (!m.HasBody) continue;
                foreach (var ins in m.Body.Instructions)
                {
                    var op = ins.Operand;
                    string target = op is MethodReference mr ? mr.FullName : "";
                    if (target.IndexOf(needle, StringComparison.OrdinalIgnoreCase) < 0) continue;
                    Console.WriteLine(m.FullName + "  -->  " + target);
                    found++;
                }
            }
        Console.WriteLine("命中 " + found + " 处");
        return 0;
    }

    // res <dll> <out.dll> <resourceName> <file> [refDir...]：只替换一个嵌入资源，其它字节原样保留
    static int ReplaceResource(string[] args)
    {
        if (args.Length < 5) { Usage(); return 2; }
        string src = args[1], outDll = args[2], resName = args[3], file = args[4];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 5; i < args.Length; i++) dirs.Add(args[i]);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var bytes = File.ReadAllBytes(file);
        int hit = 0;
        for (int i = 0; i < asm.MainModule.Resources.Count; i++)
        {
            var r = asm.MainModule.Resources[i];
            if (r.Name != resName) continue;
            int before = 0;
            if (r is EmbeddedResource er) before = er.GetResourceData().Length;
            Console.WriteLine($"  replace {r.Name}: {before} -> {bytes.Length} bytes");
            asm.MainModule.Resources[i] = new EmbeddedResource(r.Name, r.Attributes, bytes);
            hit++;
        }
        if (hit == 0) throw new InvalidOperationException("resource not found: " + resName);

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"替换资源 {hit} 个 -> {outDll}");
        return 0;
    }

    // classzh <dll> <out.dll> [refDir...]：把 DeckStatsText.ClassName 重写为职业名中文映射。
    // 该方法只用于显示（追踪器、卡组统计页）；存档与统计键存的是枚举形态（PRIEST/PALADIN…），不受影响。
    // 另一个同名函数 LocalCoreProgression.ClassName 的输出被 HeroClass 用于 Enum.Parse，绝不能动，这里只改 DeckStatsText。
    static int ClassZh(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string src = args[1], outDll = args[2];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 3; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var type = module.GetType("DeckStatsText") ?? throw new InvalidOperationException("DeckStatsText not found");
        var method = type.Methods.FirstOrDefault(m => m.Name == "ClassName" && m.Parameters.Count == 1)
            ?? throw new InvalidOperationException("DeckStatsText.ClassName not found");
        if (!method.IsStatic || method.ReturnType.FullName != "System.String")
            throw new InvalidOperationException("DeckStatsText.ClassName has an unexpected signature");

        // 用模块自己的 System.String（mscorlib），避免 ImportReference 引入新的程序集引用。
        var stringType = module.TypeSystem.String;
        var eq = new MethodReference("op_Equality", module.TypeSystem.Boolean, stringType)
        {
            HasThis = false,
        };
        eq.Parameters.Add(new ParameterDefinition(stringType));
        eq.Parameters.Add(new ParameterDefinition(stringType));
        var pairs = new (string En, string Zh)[] {
            ("WARRIOR", "战士"), ("PALADIN", "圣骑士"), ("HUNTER", "猎人"), ("ROGUE", "潜行者"),
            ("PRIEST", "牧师"), ("SHAMAN", "萨满祭司"), ("MAGE", "法师"), ("WARLOCK", "术士"),
            ("DRUID", "德鲁伊"), ("DEMONHUNTER", "恶魔猎手"), ("DEATHKNIGHT", "死亡骑士"),
            // TitleCase 形态兜底：调用方传 Warrior / Demon Hunter 时也不能静默漏译
            ("Warrior", "战士"), ("Paladin", "圣骑士"), ("Hunter", "猎人"), ("Rogue", "潜行者"),
            ("Priest", "牧师"), ("Shaman", "萨满祭司"), ("Mage", "法师"), ("Warlock", "术士"),
            ("Druid", "德鲁伊"), ("Demon Hunter", "恶魔猎手"), ("Death Knight", "死亡骑士"),
            ("DemonHunter", "恶魔猎手"), ("DeathKnight", "死亡骑士"),
        };

        var body = new MethodBody(method);
        var il = body.GetILProcessor();
        method.Body = body;

        // if (engineClass == null) return "";
        var notNull = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Brtrue, notNull));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(notNull);

        // if (engineClass.Length == 0) return "";
        var afterEmpty = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Call, eq));
        il.Append(Instruction.Create(OpCodes.Brfalse, afterEmpty));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(afterEmpty);

        foreach (var (en, zh) in pairs)
        {
            var next = Instruction.Create(OpCodes.Nop);
            il.Append(Instruction.Create(OpCodes.Ldarg_0));
            il.Append(Instruction.Create(OpCodes.Ldstr, en));
            il.Append(Instruction.Create(OpCodes.Call, eq));
            il.Append(Instruction.Create(OpCodes.Brfalse, next));
            il.Append(Instruction.Create(OpCodes.Ldstr, zh));
            il.Append(Instruction.Create(OpCodes.Ret));
            il.Append(next);
        }

        // default: 原样返回（未知职业）
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ret));

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"DeckStatsText.ClassName 已重写为 {pairs.Length} 条职业名映射（含 TitleCase） -> {outDll}");
        return 0;
    }


    // RecipeLibrary.Capital 把 recipes 里的 difficulty / style token 首字母大写后直接显示。
    // 改成「先查中文表，查不到再原样返回」，让商店卡组详情的 “环境，中等，控制” 变成中文。
    static int ZhCapital(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        string src = args[1], outDll = args[2], mapPath = args[3];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 4; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var type = module.GetType("RecipeLibrary") ?? throw new InvalidOperationException("RecipeLibrary not found");
        var method = type.Methods.FirstOrDefault(m => m.Name == "Capital" && m.Parameters.Count == 1)
            ?? throw new InvalidOperationException("RecipeLibrary.Capital not found");
        if (!method.IsStatic || method.ReturnType.FullName != "System.String")
            throw new InvalidOperationException("RecipeLibrary.Capital has an unexpected signature");

        var mapDoc = JsonDocument.Parse(File.ReadAllText(mapPath));
        var pairs = new List<(string En, string Zh)>();
        foreach (var p in mapDoc.RootElement.EnumerateObject())
            pairs.Add((p.Name, p.Value.GetString()));

        var stringType = module.TypeSystem.String;
        var eq = new MethodReference("op_Equality", module.TypeSystem.Boolean, stringType) { HasThis = false };
        eq.Parameters.Add(new ParameterDefinition(stringType));
        eq.Parameters.Add(new ParameterDefinition(stringType));

        var body = new MethodBody(method);
        var il = body.GetILProcessor();
        method.Body = body;

        foreach (var (en, zh) in pairs)
        {
            var next = Instruction.Create(OpCodes.Nop);
            il.Append(Instruction.Create(OpCodes.Ldarg_0));
            il.Append(Instruction.Create(OpCodes.Ldstr, en));
            il.Append(Instruction.Create(OpCodes.Call, eq));
            il.Append(Instruction.Create(OpCodes.Brfalse, next));
            il.Append(Instruction.Create(OpCodes.Ldstr, zh));
            il.Append(Instruction.Create(OpCodes.Ret));
            il.Append(next);
        }

        // default: 保留原实现语义——首字母大写（未知 token 不直接小写显示）；null/空原样返回
        var getLength = new MethodReference("get_Length", module.TypeSystem.Int32, stringType) { HasThis = true };
        var substring2 = new MethodReference("Substring", stringType, stringType) { HasThis = true };
        substring2.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
        substring2.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
        var substring1 = new MethodReference("Substring", stringType, stringType) { HasThis = true };
        substring1.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
        var toUpper = new MethodReference("ToUpper", stringType, stringType) { HasThis = true };
        var concat2 = new MethodReference("Concat", stringType, stringType);
        concat2.Parameters.Add(new ParameterDefinition(stringType));
        concat2.Parameters.Add(new ParameterDefinition(stringType));
        var notNull = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Brtrue, notNull));
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(notNull);
        var notEmpty = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Callvirt, getLength));
        il.Append(Instruction.Create(OpCodes.Brtrue, notEmpty));
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(notEmpty);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ldc_I4_0));
        il.Append(Instruction.Create(OpCodes.Ldc_I4_1));
        il.Append(Instruction.Create(OpCodes.Callvirt, substring2));
        il.Append(Instruction.Create(OpCodes.Callvirt, toUpper));
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ldc_I4_1));
        il.Append(Instruction.Create(OpCodes.Callvirt, substring1));
        il.Append(Instruction.Create(OpCodes.Call, concat2));
        il.Append(Instruction.Create(OpCodes.Ret));

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"RecipeLibrary.Capital 已重写为 {pairs.Count} 条中文映射（未知 token 首字母大写） -> {outDll}");
        return 0;
    }

    static int Patch(string[] args)
    {
        if (args.Length < 5) { Usage(); return 2; }
        string official = args[1], outDll = args[2], specPath = args[3], dataDir = args[4];

        using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
        var root = doc.RootElement;
        var methodRep = new Dictionary<int, Dictionary<int, string>>();
        foreach (var p in root.GetProperty("methodReplacements").EnumerateObject())
        {
            var d = new Dictionary<int, string>();
            foreach (var q in p.Value.EnumerateObject()) d[int.Parse(q.Name)] = q.Value.GetString();
            methodRep[int.Parse(p.Name)] = d;
        }
        var global = new Dictionary<string, string>();
        foreach (var p in root.GetProperty("globalReplacements").EnumerateObject())
            global[p.Name] = p.Value.GetString();
        // 原文校验表（与 methodReplacements 同结构）：上游增删方法导致下标错位时立即失败，
        // 而不是把译文静默落到错误字符串上。无 originals 的 spec（如启动器）只警告。
        var originals = new Dictionary<int, Dictionary<int, string>>();
        if (root.TryGetProperty("originals", out var origEl))
            foreach (var p in origEl.EnumerateObject())
            {
                var d = new Dictionary<int, string>();
                foreach (var q in p.Value.EnumerateObject()) d[int.Parse(q.Name)] = q.Value.GetString();
                originals[int.Parse(p.Name)] = d;
            }
        else
            Console.WriteLine("  警告: spec 无 originals 原文校验表，跳过原文核对");

        // 写回时 Cecil 会重建元数据并解析外部类型（例如参数默认值常量引用了 Assembly-CSharp）。
        // 把游戏客户端的 Managed 目录和 BepInEx 目录加入解析路径。
        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(official));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir; // <client>/BepInEx/plugins -> <client>
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 5; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs)
            if (Directory.Exists(d)) resolver.AddSearchDirectory(Path.GetFullPath(d));

        var asm = AssemblyDefinition.ReadAssembly(official,
            new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var methods = EnumerateMethods(asm.MainModule);

        int nMethod = 0, nGlobal = 0;
        var usedGlobal = new HashSet<string>();
        var errors = new List<string>();
        int specTotal = methodRep.Values.Sum(d => d.Count);
        foreach (var mi in methodRep.Keys)
            if (mi < 0 || mi >= methods.Count)
                errors.Add($"spec 方法下标越界: {mi}（官方共 {methods.Count} 个含字符串方法）");
        for (int mi = 0; mi < methods.Count; mi++)
        {
            var m = methods[mi];
            int pos = 0;
            methodRep.TryGetValue(mi, out var exact);
            originals.TryGetValue(mi, out var orig);
            var ldstrs = m.Body.Instructions
                .Where(i => i.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && i.Operand is string s && s.Length > 0)
                .ToList();
            if (exact != null)
                foreach (var pp in exact.Keys)
                    if (pp < 0 || pp >= ldstrs.Count)
                        errors.Add($"spec 位置越界: 方法 {mi} {m.FullName} pos {pp}（共 {ldstrs.Count} 条）");
            foreach (var ins in ldstrs)
            {
                string s = (string)ins.Operand;
                if (exact != null && exact.TryGetValue(pos, out var zh))
                {
                    if (orig != null && orig.TryGetValue(pos, out var expect) && expect != s)
                        errors.Add($"原文不匹配: 方法 {mi} {m.FullName} pos {pos}\n    期望: {expect}\n    实际: {s}");
                    ins.Operand = zh;
                    nMethod++;
                }
                else if (global.TryGetValue(s, out var g))
                {
                    ins.Operand = g;
                    nGlobal++;
                    usedGlobal.Add(s);
                }
                pos++;
            }
        }
        if (nMethod != specTotal)
            errors.Add($"方法级替换数不一致: 实际 {nMethod}，spec 共 {specTotal}");
        if (errors.Count > 0)
            throw new InvalidOperationException("patch 原文校验失败（" + errors.Count + " 处），已中止未写出:\n  " + string.Join("\n  ", errors.Take(30)));

        int nRes = 0;
        for (int i = 0; i < asm.MainModule.Resources.Count; i++)
        {
            var r = asm.MainModule.Resources[i];
            if (!ResourceMap.TryGetValue(r.Name, out var rel)) continue;
            string path = Path.Combine(dataDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (!File.Exists(path)) throw new FileNotFoundException("缺少汉化数据文件: " + path);
            var bytes = File.ReadAllBytes(path);
            asm.MainModule.Resources[i] = new EmbeddedResource(r.Name, r.Attributes, bytes);
            nRes++;
            Console.WriteLine($"  resource {r.Name} <- {rel} ({bytes.Length} bytes)");
        }

        // 资源断言：程序集里存在的 ResourceMap 资源必须全部替换（启动器无此类资源则跳过）
        int resPresent = asm.MainModule.Resources.Count(r => ResourceMap.ContainsKey(r.Name));
        if (resPresent > 0 && nRes != resPresent)
            throw new InvalidOperationException($"资源替换数不一致: 实际 {nRes}，应替换 {resPresent}");
        // 全局未命中白名单：6 条 Classic 文案已被方法级替换覆盖，其余未命中视为错位信号
        var globalWhitelist = new HashSet<string> {
            "Classic Decks", "Classic starter",
            "Recipe only \u2014 cards not included; build this Classic deck in Collection",
            "Recipe only \u2014 cards not included; build this Classic deck in Collection.",
            "Recipe plus missing Classic cards and a saved, ready-to-play Classic deck.",
            "Recipe plus missing Classic cards; saved as a ready-to-play Classic deck",
        };
        var unused = global.Keys.Except(usedGlobal).ToList();
        var unexpected = unused.Where(k => !globalWhitelist.Contains(k)).ToList();
        if (unexpected.Count > 0)
            throw new InvalidOperationException("全局替换未命中超出白名单（" + unexpected.Count + " 条），已中止未写出:\n  " + string.Join("\n  ", unexpected.Take(20)));

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);

        Console.WriteLine($"方法级精确替换 {nMethod} 处，新增 UI 全局替换 {nGlobal} 处，嵌入资源替换 {nRes} 个");
        Console.WriteLine($"全局映射 {global.Count} 条，命中 {usedGlobal.Count} 条，未命中 {unused.Count} 条（白名单内）");
        foreach (var k in unused.Take(20)) Console.WriteLine("  未命中: " + k);
        Console.WriteLine("输出: " + outDll);
        return 0;
    }
}
