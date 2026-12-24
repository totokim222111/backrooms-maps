"""vkrt.py: the same ray tracer on the ray tracing cores of the graphics card (Vulkan, ray queries). Scene(W, H).frame(...) as in rt.py; Scene.bake(...) for the light.
Shaders stay as they are: uniforms and pictures are rewritten into buffers, the hand-made tree walk is replaced by ray queries"""
import os, re, subprocess, hashlib, time, numpy as np, cffi, moderngl, rt
from dim import frames
HERE = os.path.dirname(os.path.abspath(__file__)); ffi = cffi.FFI(); ffi.cdef(open(f'{HERE}/vk/vk.h').read()); L = ffi.dlopen('vulkan-1.dll'); NOL = 2147483647
GLSLANG = os.environ.get('GLSLANG', 'glslangValidator')
def ck(r):
    if r != 0: raise RuntimeError(f'Vulkan result {r}')
OPAQUE = (0., 3., 4.)                                                          # kinds that every ray meets; the others are asked for one by one
WALKS = """
layout(binding=17) uniform accelerationStructureEXT world;
bool want(float k, int mode){ return mode == 0 ? k != 5. : mode == 1 ? (k != 6. && k != 1. && k != 7.) : (k == 0. || k == 3. || k == 4.); }
int trib(int id, bool mv, int geo, int prim){ ivec4 k = mv ? mi[id].k : si[id].k; return k.x + (geo == 1 ? k.y : 0) + prim; }
void castr(inout Hit h, vec3 o, vec3 d, int mode, uint mask){ rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsNoneEXT, mask, o, 1e-5, d, h.t);
  while (rayQueryProceedEXT(q)) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, false); int t = trib(cu & 0x7fffff, (cu & 0x800000) != 0, rayQueryGetIntersectionGeometryIndexEXT(q, false), rayQueryGetIntersectionPrimitiveIndexEXT(q, false)); if (want(tr[t].v0.w, mode)) rayQueryConfirmIntersectionEXT(q); }
  if (rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionTriangleEXT) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, true); h.t = rayQueryGetIntersectionTEXT(q, true); h.uv = rayQueryGetIntersectionBarycentricsEXT(q, true); h.inst = cu & 0x7fffff; h.mv = (cu & 0x800000) != 0; h.sh = int(rayQueryGetIntersectionInstanceShaderBindingTableRecordOffsetEXT(q, true)); h.tri = trib(h.inst, h.mv, rayQueryGetIntersectionGeometryIndexEXT(q, true), rayQueryGetIntersectionPrimitiveIndexEXT(q, true)); } }
vec2 ball(vec3 o, vec3 d, float r){ float b = dot(o, d), c = dot(o, o) - r*r, q = b*b - c; if (q < 0.) return vec2(1e30, -1e30); q = sqrt(q); return vec2(-b - q, -b + q); }
void near_tl(inout Hit h, int s, vec3 o, vec3 d, int mode, int skip){ castr(h, R[s]*o, R[s]*d, mode, mode == 1 ? 8u : skip == 4 ? 1u : 2u); }
void near_all(inout Hit h, vec3 o, vec3 d, int mode, int skip){ castr(h, o, d, mode, mode == 1 ? 8u : skip == 4 ? 1u : 2u); }
bool any_tl(int s, vec3 o, vec3 d, float tm, bool stat, bool move){ if (tm <= 1e-5) return false; rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsCullNoOpaqueEXT, move ? 4u : 16u, R[s]*o, 1e-5, R[s]*d, tm); while (rayQueryProceedEXT(q)) {} return rayQueryGetIntersectionTypeEXT(q, true) != gl_RayQueryCommittedIntersectionNoneEXT; }
bool any_mv(int s, vec3 o, vec3 d, float tm){ if (tm <= 1e-5) return false; rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsCullNoOpaqueEXT, 32u, R[s]*o, 1e-5, R[s]*d, tm); while (rayQueryProceedEXT(q)) {} return rayQueryGetIntersectionTypeEXT(q, true) != gl_RayQueryCommittedIntersectionNoneEXT; }
"""
SZ = dict(float=1, int=1, vec2=2, vec3=3, vec4=4, ivec2=2, ivec3=3, ivec4=4, mat3=12)
def convert(common, body, pictures):
    """-> Vulkan text, table name -> (slot, type, count)"""
    a, b = common.index('// mode 0 picture'), common.index('vec3 oct('); t = common[:a] + WALKS + common[b:] + body; tab = {}; n = 0; glob = []; load = []
    t = re.sub(r'#version 430|#pragma[^\n]*', '', t); 
    def un(m):
        nonlocal n
        ty, rest = m.group(1), m.group(2)
        if ty == 'sampler2DArray': return '\n'.join(f'layout(binding={30 + ["texc", "texn", "texa"].index(v.strip())}) uniform sampler2DArray {v.strip()};' for v in rest.split(','))
        o = []
        for v in rest.split(','):
            q = re.match(r'\s*(\w+)\s*(?:\[(\d+)\])?', v); nm, c = q.group(1), int(q.group(2) or 0); k = 3 if ty == 'mat3' else 1; tab[nm] = (n, ty, c); o.append(f'{ty} {nm}{f"[{c}]" if c else ""};')
            for i in range(max(c, 1)):
                s = n + i * k; tg = f'{nm}[{i}]' if c else nm
                if ty == 'mat3': load.append(f'{tg} = mat3(U[PC_.x + {s}].xyz, U[PC_.x + {s + 1}].xyz, U[PC_.x + {s + 2}].xyz);')
                else: sw = {1: 'x', 2: 'xy', 3: 'xyz', 4: 'xyzw'}[SZ[ty]]; load.append(f'{tg} = floatBitsToInt(U[PC_.x + {s}].{sw});' if ty[0] == 'i' else f'{tg} = U[PC_.x + {s}].{sw};')
            n += max(c, 1) * k
        return ' '.join(o)
    t = re.sub(r'(?<!\) )uniform (float|int|vec2|vec3|vec4|ivec2|ivec3|ivec4|mat3|sampler2DArray) ([^;]*);', un, t)
    t = re.sub(r'layout\(rgba32f, binding=(\d)\)(?: writeonly| readonly)? uniform(?: writeonly| readonly)? image2D (\w+);', lambda m: f'layout(std430, binding={20 + int(m.group(1))}) buffer I{m.group(1)}_ {{ vec4 {m.group(2)}[]; }};', t)
    t = re.sub(r'void main\(\)\s*\{', 'void main_(){ ', t); t = '#version 460\n#extension GL_EXT_ray_query : require\n#define imageLoad(I, P) I[(P).y*res.x + (P).x]\n#define imageStore(I, P, V) I[(P).y*res.x + (P).x] = V\nlayout(std430, binding=18) readonly buffer BU { vec4 U[]; };\nlayout(push_constant) uniform P_ { ivec4 PC_; };\n' + t + '\nvoid main(){ ' + ' '.join(load) + ' main_(); }\n'
    return t, tab, n
def spirv(text, name):
    os.makedirs(f'{HERE}/vk/spv', exist_ok=True); h = hashlib.sha1(text.encode()).hexdigest()[:16]; f = f'{HERE}/vk/spv/{name}_{h}'
    if not os.path.exists(f + '.spv'):
        open(f + '.comp', 'w', encoding='utf-8').write(text); r = subprocess.run([GLSLANG, '-V', '--target-env', 'vulkan1.2', '-o', f + '.tmp', f + '.comp'], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stdout[:3000])
        os.replace(f + '.tmp', f + '.spv')
    return open(f + '.spv', 'rb').read()
class Buf: pass
class VK:
    def __init__(s):
        app = ffi.new('VkApplicationInfo*', dict(sType=0, apiVersion=(1 << 22) | (2 << 12))); ci = ffi.new('VkInstanceCreateInfo*', dict(sType=1, pApplicationInfo=app)); p = ffi.new('VkInstance*'); ck(L.vkCreateInstance(ci, ffi.NULL, p)); s.inst = p[0]; n = ffi.new('uint32_t*'); L.vkEnumeratePhysicalDevices(s.inst, n, ffi.NULL); ds = ffi.new('VkPhysicalDevice[]', n[0]); L.vkEnumeratePhysicalDevices(s.inst, n, ds); pr = ffi.new('VkPhysicalDeviceProperties*'); s.pd = None
        for d in ds:
            L.vkGetPhysicalDeviceProperties(d, pr)
            if pr.vendorID == 0x10de: s.pd = d; break
        s.mem = ffi.new('VkPhysicalDeviceMemoryProperties*'); L.vkGetPhysicalDeviceMemoryProperties(s.pd, s.mem); s.qf = 0; pri = ffi.new('float[]', [.5]); q = ffi.new('VkDeviceQueueCreateInfo*', dict(sType=2, queueFamilyIndex=s.qf, queueCount=1, pQueuePriorities=pri))
        rq = ffi.new('XRQFeatures*'); rq.sType = 1000348013; rq.rayQuery = 1; af = ffi.new('XASFeatures*'); af.sType = 1000150013; af.pNext = rq; af.f[0] = 1; f12 = ffi.new('VkPhysicalDeviceVulkan12Features*'); f12.sType = 51; f12.pNext = af; f12.bufferDeviceAddress = 1; f12.descriptorIndexing = 1; f2 = ffi.new('VkPhysicalDeviceFeatures*'); f2.shaderInt64 = 0
        ex = [ffi.new('char[]', x) for x in (b'VK_KHR_acceleration_structure', b'VK_KHR_ray_query', b'VK_KHR_deferred_host_operations')]; ea = ffi.new('char*[]', ex); dc = ffi.new('VkDeviceCreateInfo*', dict(sType=3, pNext=f12, queueCreateInfoCount=1, pQueueCreateInfos=q, enabledExtensionCount=len(ex), ppEnabledExtensionNames=ea, pEnabledFeatures=f2)); p = ffi.new('VkDevice*'); ck(L.vkCreateDevice(s.pd, dc, ffi.NULL, p)); s.d = p[0]; p = ffi.new('VkQueue*'); L.vkGetDeviceQueue(s.d, s.qf, 0, p); s.q = p[0]
        g = lambda n, t: ffi.cast(t, L.vkGetDeviceProcAddr(s.d, n)); s.fCreate = g(b'vkCreateAccelerationStructureKHR', 'XfnCreate'); s.fSizes = g(b'vkGetAccelerationStructureBuildSizesKHR', 'XfnSizes'); s.fBuild = g(b'vkCmdBuildAccelerationStructuresKHR', 'XfnBuild'); s.fAddr = g(b'vkGetAccelerationStructureDeviceAddressKHR', 'XfnAddr')
        p = ffi.new('VkCommandPool*'); ck(L.vkCreateCommandPool(s.d, ffi.new('VkCommandPoolCreateInfo*', dict(sType=39, flags=2, queueFamilyIndex=s.qf)), ffi.NULL, p)); s.pool = p[0]; s.pc = ffi.new('VkCommandBuffer*'); ck(L.vkAllocateCommandBuffers(s.d, ffi.new('VkCommandBufferAllocateInfo*', dict(sType=40, commandPool=s.pool, level=0, commandBufferCount=1)), s.pc)); s.cb = s.pc[0]; s.pf = ffi.new('VkFence*'); ck(L.vkCreateFence(s.d, ffi.new('VkFenceCreateInfo*', dict(sType=8)), ffi.NULL, s.pf)); s.keep = []
        s.bi = ffi.new('VkCommandBufferBeginInfo*', dict(sType=42, flags=1)); s.si = ffi.new('VkSubmitInfo*', dict(sType=4, commandBufferCount=1, pCommandBuffers=s.pc)); s.mb = ffi.new('VkMemoryBarrier*', dict(sType=46, srcAccessMask=0x18000 | 0x60 | 0x600000, dstAccessMask=0x18000 | 0x60 | 0x600000))
    def begin(s): ck(L.vkBeginCommandBuffer(s.cb, s.bi)); return s.cb
    def barrier(s): L.vkCmdPipelineBarrier(s.cb, 0x10000, 0x10000, 0, 1, s.mb, 0, ffi.NULL, 0, ffi.NULL)
    def end(s): ck(L.vkEndCommandBuffer(s.cb)); ck(L.vkQueueSubmit(s.q, 1, s.si, s.pf[0])); r = L.vkWaitForFences(s.d, 1, s.pf, 1, 30 * 10 ** 9); ck(r); L.vkResetFences(s.d, 1, s.pf)
    def buffer(s, size, data=None, host=False, usage=0):
        """device local; host: mapped and cached"""
        size = max(int(size), 64); b = Buf(); b.size = size; u = 0x20 | 1 | 2 | 0x20000 | 0x80000 | usage; p = ffi.new('VkBuffer*'); ck(L.vkCreateBuffer(s.d, ffi.new('VkBufferCreateInfo*', dict(sType=12, size=size, usage=u, sharingMode=0)), ffi.NULL, p)); b.b = p[0]; r = ffi.new('VkMemoryRequirements*'); L.vkGetBufferMemoryRequirements(s.d, b.b, r); fl = ffi.new('VkMemoryAllocateFlagsInfo*', dict(sType=1000060000, flags=2)); p = ffi.new('VkDeviceMemory*'); ck(L.vkAllocateMemory(s.d, ffi.new('VkMemoryAllocateInfo*', dict(sType=5, pNext=fl, allocationSize=r.size, memoryTypeIndex=s.mtype(r.memoryTypeBits, 0xe if host else 1))), ffi.NULL, p)); b.m = p[0]; ck(L.vkBindBufferMemory(s.d, b.b, b.m, 0)); b.a = L.vkGetBufferDeviceAddress(s.d, ffi.new('VkBufferDeviceAddressInfo*', dict(sType=1000244001, buffer=b.b)))
        if host: pp = ffi.new('void**'); ck(L.vkMapMemory(s.d, b.m, 0, size, 0, pp)); b.np = np.frombuffer(ffi.buffer(pp[0], size), 'u1')
        if data is not None: s.write(b, data)
        return b
    def mtype(s, bits, want):
        for w in (want, want & ~8, 6 if want > 1 else 1):
            for i in range(s.mem.memoryTypeCount):
                if bits >> i & 1 and (s.mem.memoryTypes[i].propertyFlags & w) == w: return i
        raise RuntimeError('memory')
    def free(s, b): L.vkDestroyBuffer(s.d, b.b, ffi.NULL); L.vkFreeMemory(s.d, b.m, ffi.NULL)
    def write(s, b, data, at=0):
        a = np.ascontiguousarray(data).view('u1').ravel() if isinstance(data, np.ndarray) else np.frombuffer(data, 'u1')
        if hasattr(b, 'np'): b.np[at:at + len(a)] = a; return
        t = s.buffer(len(a), host=True); t.np[:len(a)] = a; s.begin(); L.vkCmdCopyBuffer(s.cb, t.b, b.b, 1, ffi.new('VkBufferCopy*', (0, at, len(a)))); s.end(); s.free(t)
    def read(s, b, at=0, size=None):
        size = size or b.size; t = s.buffer(size, host=True); s.begin(); s.barrier(); L.vkCmdCopyBuffer(s.cb, b.b, t.b, 1, ffi.new('VkBufferCopy*', (at, 0, size))); s.end(); o = t.np.copy(); s.free(t); return o
    def texture(s, A, repeat):
        """layers of rgba bytes -> picture array with all its sizes"""
        lv = [np.ascontiguousarray(A)]; n, h, w, _ = A.shape
        while lv[-1].shape[1] > 1 and lv[-1].shape[2] > 1: x = lv[-1].astype('u2'); lv.append(((x[:, ::2, ::2] + x[:, 1::2, ::2] + x[:, ::2, 1::2] + x[:, 1::2, 1::2] + 2) >> 2).astype('u1'))
        p = ffi.new('VkImage*'); ic = ffi.new('VkImageCreateInfo*', dict(sType=14, imageType=1, format=37, mipLevels=len(lv), arrayLayers=n, samples=1, tiling=0, usage=2 | 4, sharingMode=0, initialLayout=0)); ic.extent.width, ic.extent.height, ic.extent.depth = w, h, 1; ck(L.vkCreateImage(s.d, ic, ffi.NULL, p)); im = p[0]; r = ffi.new('VkMemoryRequirements*'); L.vkGetImageMemoryRequirements(s.d, im, r); p = ffi.new('VkDeviceMemory*'); ck(L.vkAllocateMemory(s.d, ffi.new('VkMemoryAllocateInfo*', dict(sType=5, allocationSize=r.size, memoryTypeIndex=s.mtype(r.memoryTypeBits, 1))), ffi.NULL, p)); ck(L.vkBindImageMemory(s.d, im, p[0], 0))
        t = s.buffer(sum(x.nbytes for x in lv), host=True); cp = ffi.new('VkBufferImageCopy[]', len(lv)); o = 0
        for i, x in enumerate(lv): t.np[o:o + x.nbytes] = x.ravel(); c = cp[i]; c.bufferOffset = o; c.imageSubresource.aspectMask = 1; c.imageSubresource.mipLevel = i; c.imageSubresource.layerCount = n; c.imageExtent.width, c.imageExtent.height, c.imageExtent.depth = x.shape[2], x.shape[1], 1; o += x.nbytes
        def lay(a, b, sa, da): q = ffi.new('VkImageMemoryBarrier*', dict(sType=45, srcAccessMask=sa, dstAccessMask=da, oldLayout=a, newLayout=b, srcQueueFamilyIndex=0xffffffff, dstQueueFamilyIndex=0xffffffff, image=im)); q.subresourceRange.aspectMask = 1; q.subresourceRange.levelCount = len(lv); q.subresourceRange.layerCount = n; L.vkCmdPipelineBarrier(s.cb, 0x10000, 0x10000, 0, 0, ffi.NULL, 0, ffi.NULL, 1, q)
        s.begin(); lay(0, 7, 0, 0x1000); L.vkCmdCopyBufferToImage(s.cb, t.b, im, 7, len(lv), cp); lay(7, 5, 0x1000, 0x20); s.end(); s.free(t)
        vc = ffi.new('VkImageViewCreateInfo*', dict(sType=15, image=im, viewType=5, format=37)); vc.subresourceRange.aspectMask = 1; vc.subresourceRange.levelCount = len(lv); vc.subresourceRange.layerCount = n; p = ffi.new('VkImageView*'); ck(L.vkCreateImageView(s.d, vc, ffi.NULL, p)); v = p[0]; m = 0 if repeat else 2; p = ffi.new('VkSampler*'); ck(L.vkCreateSampler(s.d, ffi.new('VkSamplerCreateInfo*', dict(sType=31, magFilter=1, minFilter=1, mipmapMode=1, addressModeU=m, addressModeV=m, addressModeW=m, maxLod=16.)), ffi.NULL, p)); return p[0], v
    def tree(s, build, counts, ranges, old=None, rec=False):
        """acceleration structure from a filled XBuild. rec: only record it"""
        if old is None:
            sz = ffi.new('XSizes*'); sz.sType = 1000150020; s.fSizes(s.d, 1, build, counts, sz); o = Buf(); o.buf = s.buffer(sz.size, usage=0x100000); o.scr = s.buffer(sz.buildScratch + 256); c = ffi.new('XCreate*', dict(sType=1000150017, buffer=o.buf.b, size=sz.size, type=build.type)); p = ffi.new('XAS*'); ck(s.fCreate(s.d, c, ffi.NULL, p)); o.h = p; o.addr = s.fAddr(s.d, ffi.new('XAddrInfo*', dict(sType=1000150002, **{'as': p[0]})))
        else: o = old
        build.dst = o.h[0]; build.scratchData.deviceAddress = (o.scr.a + 255) & ~255; rp = ffi.new('XRange*[]', [ranges]); 
        if not rec: s.begin()
        s.fBuild(s.cb, 1, build, rp); s.barrier()
        if not rec: s.end(); s.free(o.scr) if build.type == 1 else None
        s.keep = [build, ranges, rp]; return o
    def program(s, text, tab, n, name, binds, tex, sets=1):
        """binds: binding -> 's' storage buffer | 'a' tree | 't' picture"""
        code = spirv(text, name); g = Buf(); g.tab = tab; g.U = np.zeros((max(n, 1), 4), 'f4'); g.ub = s.buffer(g.U.nbytes, host=True); g.binds = binds; T = dict(s=7, a=1000150000, t=1); lb = ffi.new('VkDescriptorSetLayoutBinding[]', len(binds))
        for i, (b, k) in enumerate(binds.items()): lb[i].binding = b; lb[i].descriptorType = ffi.cast('VkDescriptorType', T[k]); lb[i].descriptorCount = 1; lb[i].stageFlags = 0x20
        p = ffi.new('VkDescriptorSetLayout*'); ck(L.vkCreateDescriptorSetLayout(s.d, ffi.new('VkDescriptorSetLayoutCreateInfo*', dict(sType=32, bindingCount=len(binds), pBindings=lb)), ffi.NULL, p)); g.sl = p; pl = ffi.new('VkPipelineLayout*'); ck(L.vkCreatePipelineLayout(s.d, ffi.new('VkPipelineLayoutCreateInfo*', dict(sType=30, setLayoutCount=1, pSetLayouts=p, pushConstantRangeCount=1, pPushConstantRanges=ffi.new('VkPushConstantRange*', (0x20, 0, 16)))), ffi.NULL, pl)); g.pl = pl[0]
        cw = ffi.from_buffer('uint32_t[]', bytearray(code)); sm = ffi.new('VkShaderModule*'); ck(L.vkCreateShaderModule(s.d, ffi.new('VkShaderModuleCreateInfo*', dict(sType=16, codeSize=len(code), pCode=cw)), ffi.NULL, sm)); nm = ffi.new('char[]', b'main'); pc = ffi.new('VkComputePipelineCreateInfo*', dict(sType=29, layout=g.pl)); pc.stage.sType = 18; pc.stage.stage = 0x20; pc.stage.module = sm[0]; pc.stage.pName = nm; pp = ffi.new('VkPipeline*'); ck(L.vkCreateComputePipelines(s.d, ffi.NULL, 1, pc, ffi.NULL, pp)); g.p = pp[0]
        ps = ffi.new('VkDescriptorPoolSize[]', 3)
        for i, k in enumerate('sat'): ps[i].type = ffi.cast('VkDescriptorType', T[k]); ps[i].descriptorCount = 20 * sets
        dp = ffi.new('VkDescriptorPool*'); ck(L.vkCreateDescriptorPool(s.d, ffi.new('VkDescriptorPoolCreateInfo*', dict(sType=33, maxSets=sets, poolSizeCount=3, pPoolSizes=ps)), ffi.NULL, dp)); ds = ffi.new('VkDescriptorSet[]', sets); ck(L.vkAllocateDescriptorSets(s.d, ffi.new('VkDescriptorSetAllocateInfo*', dict(sType=34, descriptorPool=dp[0], descriptorSetCount=sets, pSetLayouts=ffi.new('VkDescriptorSetLayout[]', [p[0]] * sets))), ds)); g.ds = ds; g.dp = [ffi.new('VkDescriptorSet*', ds[i]) for i in range(sets)]; [s.bind(g, 18, g.ub, i) for i in range(sets)]
        for i, (sa, v) in enumerate(tex):
            if 30 + i in binds: [s.bind(g, 30 + i, (sa, v), j) for j in range(sets)]
        return g
    def bind(s, g, b, x, j=0):
        w = ffi.new('VkWriteDescriptorSet*', dict(sType=35, dstSet=g.ds[j], dstBinding=b, descriptorCount=1)); k = g.binds[b]
        if k == 's': i = ffi.new('VkDescriptorBufferInfo*', (x.b, 0, x.size)); w.descriptorType = 7; w.pBufferInfo = i
        elif k == 't': i = ffi.new('VkDescriptorImageInfo*'); i.sampler, i.imageView = x; i.imageLayout = 5; w.descriptorType = 1; w.pImageInfo = i
        else: i = ffi.new('XWrite*', dict(sType=1000150007, count=1, p=x.h)); w.descriptorType = ffi.cast('VkDescriptorType', 1000150000); w.pNext = i
        L.vkUpdateDescriptorSets(s.d, 1, w, 0, ffi.NULL)
    def set(s, g, **k):
        for a, v in k.items():
            if a not in g.tab: continue
            sl, ty, c = g.tab[a]; v = np.asarray(v, 'i4' if ty[0] == 'i' else 'f4'); U = g.U.view('i4') if ty[0] == 'i' else g.U
            if ty == 'mat3': v = v.reshape(-1, 3, 3); U[sl:sl + 3 * len(v), :3] = v.reshape(-1, 3)
            else: v = v.reshape(max(c, 1), -1); U[sl:sl + len(v), :v.shape[1]] = v
    def run(s, g, x, y=1, rec=None):
        g.ub.np[:g.U.nbytes] = g.U.view('u1').ravel(); s.begin()
        if rec: rec()
        s.go(g, x, y); s.end()
    def go(s, g, x, y=1, j=0, pc=(0, 0, 0, 0), bar=True):
        L.vkCmdBindPipeline(s.cb, 1, g.p); L.vkCmdBindDescriptorSets(s.cb, 1, g.pl, 0, 1, g.dp[j], 0, ffi.NULL); L.vkCmdPushConstants(s.cb, g.pl, 0x20, 0, 16, ffi.new('int32_t[4]', pc)); L.vkCmdDispatch(s.cb, x, y, 1); s.barrier() if bar else None
class Scene(rt.Scene):
    def __init__(s, W=1920, H=1080, light=True):
        s.W, s.H = W, H; s.v = v = VK(); os.chdir(HERE); z = np.load('data/scene.npz', allow_pickle=True); s.blas = z['blas'].item(); s.off = z['off'].item(); rt.OFFS.update(s.off); s.nl = int(z['nl']); tr, ix = z['tris'].copy(), z['ix'].copy(); names = list(s.blas); st = [int(z['tri0'].item()[n]) for n in names] + [len(tr)]; s.mesh = {}; pos = np.zeros((len(tr) * 3, 3), 'f4')
        for i, n in enumerate(names):                                          # solid triangles first, the odd ones behind
            a, b = st[i], st[i + 1]; o = np.isin(tr[a:b, 3], OPAQUE); k = np.argsort(~o, kind='stable'); tr[a:b] = tr[a:b][k]; ix[a:b] = ix[a:b][k]; s.mesh[self_root(s.blas[n])] = (i, a, int(o.sum()), b - a)
        pos[0::3] = tr[:, :3]; pos[1::3] = tr[:, :3] + tr[:, 4:7]; pos[2::3] = tr[:, :3] + tr[:, 8:11]; pb = v.buffer(pos.nbytes, pos); s.trees = {}
        for r, (i, a, no, n) in s.mesh.items():
            parts = [(q, m, f) for q, m, f in ((a, no, 1), (a + no, n - no, 2))]; g = ffi.new('XGeom[]', 2); rg = ffi.new('XRange[]', 2); ct = ffi.new('uint32_t[]', 2)
            for k, (q, m, f) in enumerate(parts): t = g[k]; t.sType = 1000150006; t.geometryType = 0; t.flags = f; t.geometry.triangles.sType = 1000150005; t.geometry.triangles.vertexFormat = 106; t.geometry.triangles.vertexData.deviceAddress = pb.a + q * 36; t.geometry.triangles.vertexStride = 12; t.geometry.triangles.maxVertex = max(m * 3 - 1, 0); t.geometry.triangles.indexType = 1000165000; rg[k].primitiveCount = m; ct[k] = m
            b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 1; b.flags = 4; b.geometryCount = 2; b.pGeometries = g; s.trees[r] = v.tree(b, ct, rg)
        v.free(pb); s.b = {1: v.buffer(tr.nbytes, tr), 2: v.buffer(ix.nbytes, ix), 3: v.buffer(z['v'].nbytes, z['v'])}; m = rt.matbuf(); s.b[8] = v.buffer(m.nbytes, m)
        s.tex = [v.texture(np.load(f'tex/{f}.npy')[:, ::(k := (np.load(f'tex/{f}.npy', mmap_mode='r').shape[1] // rt.LAYER if f != 'asset' else 1)), ::k], f != 'asset') for f in ('color', 'normal', 'asset')]
        Lt = np.zeros(s.nl * 4, 'u4'); s.haslight = {}
        for n, (_, a, k) in s.off.items():
            f = f'data/lit_{n}.npy'; e = np.load(f, mmap_mode='r') if light and os.path.exists(f) else (); s.haslight[n] = ok = len(e) == k * 4
            if ok: Lt[a * 4:(a + k) * 4] = e
        s.b[9] = v.buffer(Lt.nbytes, Lt); si, sr = z['si'].copy(), [int(q) for q in z['sroot']] ; s.stat = s.records(si, np.array([0 if i < s.cut(z, 1) else 1 if i < s.cut(z, 2) else 2 if i < s.cut(z, 3) else 3 for i in range(len(si))])); s.b[5] = v.buffer(si.nbytes, s.stat[0])
        s.MAXI = len(si) + 700; s.b[7] = v.buffer(64); s.ib = v.buffer(s.MAXI * 64, host=True); s.top = None; s.P = {}; s.common = open('gl/common.glsl', encoding='utf-8').read(); s.src = lambda n: open(f'gl/{n}.glsl', encoding='utf-8').read(); s.slots = []; s.turn = 0
    def cut(s, z, k): c = z['nshell']; return int(np.cumsum(c)[k - 1])
    def records(s, rec, sh):
        """records of rt.packi -> records for the shader, matrices to the shell, tree addresses, masks"""
        rec = rec.copy(); bi = rec.view('i4'); inv = np.zeros((len(rec), 4, 4)); inv[:, 3, 3] = 1; inv[:, :3] = rec[:, :12].reshape(-1, 3, 4); M = np.linalg.inv(inv[:, :3, :3]); M = np.concatenate([M, -M @ inv[:, :3, 3:]], 2); roots = bi[:, 12].copy(); fl = bi[:, 13].copy(); q = np.array([s.mesh[r][1:3] for r in roots], 'i4').reshape(-1, 2); bi[:, 12] = q[:, 0]; bi[:, 13] = q[:, 1]; ad = np.array([s.trees[r].addr for r in roots], 'u8'); mask = 2 | np.where(fl & 4, 0, 1) | np.where(fl & 2, 0, 4); return rec, M, ad, mask.astype('u4'), np.asarray(sh, int)
    def world(s, R, mv, shells=None, ib=None):
        """fills the list of things for the top tree; returns how many"""
        dt = np.dtype([('m', 'f4', (3, 4)), ('id', 'u4'), ('sb', 'u4'), ('ad', 'u8')]); out = []
        for (rec, M, ad, mask, sh), mvf in ((s.stat, 0), (mv, 1)):
            if rec is None or not len(rec): continue
            k = sh < 3 if shells is None else np.isin(sh, shells); a = np.zeros(int(k.sum()), dt); X = M[k]; a['m'] = np.einsum('nij,njk->nik', R[np.minimum(sh[k], 2)], X); a['id'] = np.flatnonzero(k).astype('u4') | (mvf << 23) | ((mask[k] | (np.where(mask[k] & 4, 32, 0).astype('u4') if mvf else 8 | np.where(mask[k] & 4, 16, 0).astype('u4'))) << 24); a['sb'] = np.minimum(sh[k], 2).astype('u4') | (1 << 24); a['ad'] = ad[k]; out.append(a)
        a = np.concatenate(out); (ib or s.ib).np[:a.nbytes] = a.view('u1').ravel(); return len(a)
    def toptree(s, n, rec=True, ib=None, top=None, new=False):
        g = ffi.new('XGeom*'); g.sType = 1000150006; g.geometryType = 2; g.geometry.instances.sType = 1000150004; g.geometry.instances.data.deviceAddress = (ib or s.ib).a; b = ffi.new('XBuild*'); b.sType = 1000150000; b.type = 0; b.flags = 4; b.geometryCount = 1; b.pGeometries = g; rg = ffi.new('XRange*'); rg.primitiveCount = n
        if new: return s.v.tree(b, ffi.new('uint32_t*', s.MAXI), rg)
        if top is not None: s.v.tree(b, None, rg, top, rec); return (g, b, rg, s.v.keep)
        if s.top is None: s.top = s.v.tree(b, ffi.new('uint32_t*', s.MAXI), rg)
        else: s.v.tree(b, None, rg, s.top, rec)
        s.gk = g
    def moving(s, L):
        """lists -> records (or what packl made of them in a helper process)"""
        tn, b, roots = L if isinstance(L, tuple) else rt.packl(L, s.blas)
        if all(r < 0 for r in roots): return (None,) * 5
        n = len(b); used = [r for r in roots if r >= 0]; cnt = L[3] if isinstance(L, tuple) and len(L) > 3 else None; sh = np.zeros(n, int); i = 0
        for k, r in enumerate(roots):
            if r < 0: continue
            m = leaves(tn, r); sh[i:i + m] = k; i += m
        assert i == n, (i, n); return s.records(b, sh)
    def program(s, n, binds, sets=1):
        if n not in s.P: t, tab, k = convert(s.common, s.src(n), None); s.P[n] = s.v.program(t, tab, k, n, binds, s.tex, sets); s.P[n].n = k; [s.v.bind(s.P[n], b, s.b[b], j) for b in (1, 2, 3, 5, 7, 8, 9) for j in range(sets)]
        return s.P[n]
    NS, NG, MAXS = 2, 4, 64                                                    # pictures under way, moments of a picture, samples
    def ready(s):
        """buffers of the picture, trees of the moments, two sets of everything the processor writes"""
        v = s.v; W, H = s.W, s.H; ST = 0x20; F = {**{b: 's' for b in (1, 2, 3, 5, 7, 8, 9, 18, 20, 21, 22)}, 17: 'a', 30: 't', 31: 't', 32: 't'}; q = s.program('render', F, s.NS * s.NG); n = W * H * 16; s.GB = [v.buffer(n) for _ in range(5)]; s.PY = v.buffer(n); s.O8 = v.buffer(W * H * 4); f = s.fin = v.program(open('gl/finish.comp', encoding='utf-8').read(), {}, 4, 'finish', {b: 's' for b in (18, 20, 21, 22, 23, 24, 25, 26)}, [], s.NS)
        s.world(np.stack([np.eye(3)] * 4), (None,) * 5); s.tops = [s.toptree(len(s.stat[0]) - 1, False, new=True) for _ in range(s.NG)]; nc = s.MAXS + 2
        for k in range(s.NS):
            x = Buf(); x.ub = v.buffer(max(q.n, 4) * 16 * (s.MAXS + 1), host=True); x.ib = [v.buffer(s.MAXI * 64, host=True) for _ in range(s.NG)]; x.mi = [v.buffer(700 * 80, host=True) for _ in range(s.NG)]; x.out = v.buffer(W * H * 4, host=True); x.cb = ffi.new('VkCommandBuffer[]', nc); ck(L.vkAllocateCommandBuffers(v.d, ffi.new('VkCommandBufferAllocateInfo*', dict(sType=40, commandPool=v.pool, level=0, commandBufferCount=nc)), x.cb)); x.pf = ffi.new('VkFence*'); ck(L.vkCreateFence(v.d, ffi.new('VkFenceCreateInfo*', dict(sType=8)), ffi.NULL, x.pf)); x.busy = False; x.k = k; s.slots.append(x)
            for g in range(s.NG): j = k * s.NG + g; v.bind(q, 18, x.ub, j); v.bind(q, 7, x.mi[g], j); v.bind(q, 17, s.tops[g], j); [v.bind(q, 20 + i, s.GB[i], j) for i in range(3)]
            v.bind(f, 18, x.ub, k); [v.bind(f, 20 + i, s.GB[i], k) for i in range(5)]; v.bind(f, 25, s.PY, k); v.bind(f, 26, s.O8, k)
    def submit(s, cam, things, st, spp=8, f=0, tm=None, fov=74., expo=1., fade=1., wb=(1., 1., 1.), grain=.020, aperture=0., focus=6., group=1, still=False, bands=1, glow=.10, sat=1.06, **_):
        """hands a picture to the graphics card and comes back at once; fetch(slot) waits for it"""
        if not s.slots: s.ready()
        v = s.v; W, H = s.W, s.H; q = s.P['render']; x = s.slots[s.turn]; s.turn = (s.turn + 1) % s.NS; assert not x.busy; A = lambda k: np.asarray(st[k], 'f4'); tm = tm or (lambda i: 0.); keep = []; subs = []; N = q.n; old = v.cb
        v.set(q, res=(W, H), tile=(0, 0), frame=int(f), tanx=float(np.tan(np.radians(fov / 2))), aperture=float(aperture), focus=float(focus), grp=A('grp'), fog=A('fog'), spot=A('spot'), spotd=A('spotd'), spots=np.asarray(st['spots'], 'i4'), cloud=float(st.get('cloud', 1.)), caus=float(st.get('caus', 1.)))
        v.cb = x.cb[0]; L.vkBeginCommandBuffer(v.cb, v.bi); v.barrier(); group = spp if still else max(group, -(-spp // s.NG)); gi = -1; U = x.ub.np
        for i in range(spp):
            if i % group == 0:
                gi += 1; T = float(tm(i)); R = np.stack(frames(T)); mv = s.moving(things(i)); m = s.world(R, mv, ib=x.ib[gi])
                if mv[0] is not None: x.mi[gi].np[:mv[0].nbytes] = mv[0].view('u1').ravel()
                v.set(q, R=np.stack([r.T for r in R]), time=T if T < 440. or T > 550. else T - 500.); keep.append(s.toptree(m, True, x.ib[gi], s.tops[gi]))
            P, a, b, c = cam(i); v.set(q, cp=P, cx=a, cy=b, cz=c, samp=i); U[i * N * 16:(i + 1) * N * 16] = q.U.view('u1').ravel()
        L.vkEndCommandBuffer(v.cb)
        for i in range(spp): v.cb = x.cb[1 + i]; L.vkBeginCommandBuffer(v.cb, v.bi); v.go(q, (W + 7) // 8, (H + 7) // 8, x.k * s.NG + i // group, (i * N, 0, 0, 0)); L.vkEndCommandBuffer(v.cb)
        w = np.zeros((4, 4), 'f4'); w[0] = W, H, spp, expo; w[1] = f % 1000, fade, grain, glow; w[2, :3] = wb; w[2, 3] = sat; at = s.MAXS * N * 16; U[at:at + 64] = w.view('u1').ravel(); F = s.fin; v.cb = x.cb[1 + spp]; L.vkBeginCommandBuffer(v.cb, v.bi); g8 = lambda a, b: ((a + 7) // 8, (b + 7) // 8); BA = s.MAXS * N
        for i in range(3): v.go(F, *g8(W, H), x.k, (0, i, BA, 0))
        for i in range(1, 8): v.go(F, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (1, i, BA, 0))
        for i in range(6, 0, -1): v.go(F, *g8(max(W >> i, 1), max(H >> i, 1)), x.k, (2, i, BA, 0))
        v.go(F, *g8(W, H), x.k, (3, 0, BA, 0)); L.vkCmdCopyBuffer(v.cb, s.O8.b, x.out.b, 1, ffi.new('VkBufferCopy*', (0, 0, W * H * 4))); v.barrier(); L.vkEndCommandBuffer(v.cb); v.cb = old
        for i in range(spp + 2): ck(L.vkQueueSubmit(v.q, 1, ffi.new('VkSubmitInfo*', dict(sType=4, commandBufferCount=1, pCommandBuffers=x.cb + i)), x.pf[0] if i == spp + 1 else ffi.NULL))
        x.busy = True; x.keep = keep; return x
    def fetch(s, x): ck(L.vkWaitForFences(s.v.d, 1, x.pf, 1, 120 * 10 ** 9)); L.vkResetFences(s.v.d, 1, x.pf); x.busy = False; return x.out.np.reshape(s.H, s.W, 4)[..., :3].copy()
    def frame(s, *a, raw=False, spp=8, **k):
        im = s.fetch(s.submit(*a, spp=spp, **k)); return np.frombuffer(s.v.read(s.GB[0]).tobytes(), 'f4').reshape(s.H, s.W, 4)[::-1, :, :3] / spp if raw else im
    def gdist(s, spp): return s.v.read(s.GB[2]).view('f4').reshape(s.H, s.W, 4)[..., 3] / spp
def self_root(b): return int(b[0])
def leaves(tn, r):
    oi = tn.view('i4'); n = 0; st = [r]
    while st:
        k = st.pop()
        for a in (0, 8):
            c, m = int(oi[k, a + 3]), int(oi[k, a + 7])
            if m > 0: n += m if tn[k, a] < 1e29 else 0
            else: st.append(c)
    return n
