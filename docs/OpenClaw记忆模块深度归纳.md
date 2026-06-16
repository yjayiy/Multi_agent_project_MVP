# OpenClaw��С��Ϻ������ģ����ȹ���

> **�ĵ�˵��**�����Ļ��ڡ�OpenClaw �ܹ���ʵ��ԭ������ȷ���������С��Ϻ���.md����8 ������½������������� OpenClaw �ٷ������ĵ���memory��context-engine��agent-loop��multi-agent������ϵ����չ��  
> **���ö���**����Ҫ���� OpenClaw ����/������/Skills �ֲ������ߡ�����׼���ߡ��Լ�ϣ���Աȴ�ͳ Agent ��Ŀ�Ĺ���ʦ��  
> **�汾��׼**��OpenClaw �ܹ�˼· + 2026 ��ٷ� memory/context-engine �ĵ���  
> **�Ķ�����**���ȶ� ��1 ������ ��2 �Ĳ�ģ�ͽ�����ͼ���ٰ������� Context Engine�����ڼ���������ά���ס�

---

## 1. ������OpenClaw ����䡹������ʲô

�� OpenClaw�������׳ơ�С��Ϻ�����У�**�����䡹����һ���� MemoryService �ĵ���ģ��**�������ɶ�����������ͬ���ɵ�**�ֲ������ϵ**���ٷ��ĵ��롶С��Ϻ��⡷һ�µ�ǿ����

- ģ��**û������״̬**�����ܡ���ס���ģ����ն�Ҫ**���̻�ɼ���**��
- **Context Engine�����������棩** ��������һ��ģ��ʵ�ʿ���ʲô����
- **Transcript���Ự transcript��** �ǶԻ��ߵ�Ȩ����ʷ��
- **Skills** �Ǿ�̬ע��ĸ�λ֪ʶ�����ǶԻ���ʷ��
- **���ڼ���** ��Ҫ�� **memory ����**���� memory-core��memory-wiki��memory-lancedb���ṩ�����档

��һ���׻�������

> **OpenClaw �ļ��� = �����¼���� + �����İ��� + ��ѡ���ڼ��� + ��̬�����ֲ᣻Gateway ������ȣ�Agent �������ѣ����������չ�洢�������̬��**

�������ࡸ��ͳ Agent ��Ŀ���� `messages[]` �ضϺ����� prompt���򵥶���һ�� RAG ����ͬ��OpenClaw ��**�Ự������**��д�������ж��У���**�����Ĳ���**���ɲ�� Context Engine����**����֪ʶ**��Markdown �ļ� + �������� + �������������߽磬����ȫ���ѽ�һ������ Prompt ��һ�������⡣

---

## 2. ������ϵ�Ĳ�ģ��

��ϡ�С��Ϻ��⡷��8 ��ٷ� memory �ĵ����ɽ� OpenClaw ���������������Ϊ�Ĳ㣺

| �㼶 | ���� | �洢��̬ | ��Ҫְ�� | ���������� |
|------|------|----------|----------|------------|
| L0 | **�Ự transcript** | �� `sessionKey` �ĻỰ�ļ� | Ȩ���Ի���ʷ���ŶӴ��С������д�� | Agent Loop����ơ��ط� |
| L1 | **Context Engine ������** | ����˽������ + ��װ��ͼ | �� token Ԥ���� `assemble` �������룻`ingest/compact` ͬ����ѹ�� | ÿ��ģ�͵���ǰ |
| L2 | **Skills ��̬֪ʶ** | workspace / `~/.openclaw/skills` | Agent ����ʱ����ע�� system prompt | Agent ���������߹淶 |
| L3 | **���ڼ�����** | `MEMORY.md`��`memory/YYYY-MM-DD.md`��SQLite/LanceDB �� | ���������wiki ���롢��Ự recall | `memory_search` / `memory_get` ���� |

�Ĳ��ϵ���߼����򣩣�

```
��վ��Ϣ �� ·��(sessionKey) �� L0 ׷�� transcript
         �� L1 assemble���� L0 + ��������ѡƬ�Σ�
         �� L2 Skills ���� system ��
         �� ģ������ �� ���߿��ܵ� L3 memory_search
         �� L1 afterTurn/ingest ͬ�� �� L0 �־û� assistant ���
```

**���ԭ������С��Ϻ��⣩��**

1. **��·�ɡ��� assemble**��Context ���Բ��ܷ�����������Ϣ���ĸ� Agent ������ sessionKey��  
2. **���Կɲ�Ρ����̼����ں���**��������������Զ��� compact������ί�� `compactEmbeddedPiSessionDirect` ��֤ pi �Ự��ʽһ�¡�  
3. **����ʧ�ܲ�����**����������Ӧ����Ϊ�ս�� + ��־������ hallucinate ��ʵ��  
4. **Skills �𻵲�����ע��**��allowlist ���ȣ�doctor/��־���ϣ������ð�� prompt��

---

## 3. L0���Ự���䣨Transcript������ ����ġ��ػ���

### 3.1 sessionKey ��Ի���

�� OpenClaw �У�**�������Ȱ󶨵����Ի��ߡ����ǡ��û�����Agent ID��**����С��Ϻ��⡷��7.3 ��ϸ˵����

- **`agentId`**�������� workspace��auth���˸�Ŀ¼���� Agent ���룩��  
- **`sessionKey`**����һ��**���жԻ�Ͱ**����ͬ Agent �¿��ж��Ⱥ����� DM�����˺ŷ�Ͱ��  
- **`dmScope`**��`main` / `per-peer` / `per-channel-peer` �ȣ����� DM �Ƿ��۵��� main �Ự��  
- **`identityLinks`**��ͬһ���ڲ�ͬ provider �� id ��һ�������ظ��Ự�ߡ�

Agent ����·������5����ȷ��**ͬ sessionKey �ϴ���**��`runEmbeddedPiAgent` + ���У������� transcript �ļ���**�����ļ���д��**��Ĭ�� acquire ��ʱԼ 60s������ֹ����̲���д����ʷ��

### 3.2 Ϊ�� L0 �ǡ�Ȩ����ʷ��

- Context Engine �� `assemble` ��������**��ͼ**�����ܲü���ժҪ�����ڻ���  
- **Transcript �ļ�**�������������ط����ݣ�  
- ѹ����compact�������������ת session �ļ��������ı�֤���̼��ɣ�`CompactResult.sessionId/sessionFile` ָ���̻Ự����

### 3.3 �봫ͳ Agent �Ա�

| ��ͳ���� | OpenClaw L0 |
|----------|-------------|
| �ڴ� `messages[]`������������ʧ | �� sessionKey ���� + д�� |
| ���û����Ự | ��ͨ������Ⱥ���� Agent�����˺ŷ�Ͱ |
| ������������д history | ͬ sessionKey ���� + �ļ��� |

---

## 4. L1��Context Engine�����������棩���� ����ġ�����ʦ��

��С��Ϻ��⡷��8.1 ������ OpenClaw������/�������䡹�ĺ��ġ��ٷ� context-engine �ĵ���һ�������������ڱ�׼����

### 4.1 �ڶ˵�����·�е�λ��

**�̶�˳��**�����ɵߵ�����

```
perceive �� intent_route �� resolveAgentRoute(sessionKey)
       �� �Ự���� + д��
       �� contextEngine.assemble
       �� pi-agent��ģ�� + ����ѭ����
       �� finalizeHarnessContextEngineTurn��afterTurn / ingest��
       �� transcript �־û�
```

**���**���� assemble ��·��֮ǰ��Context ���Կ�����Ⱦ����Ϣ��˭������ assemble ��·��֮�������ֻӰ�졸����ģ�Ϳ�ʲô������Ӱ��·�ɹ�ƽ�ԡ�

### 4.2 �Ĵ��������ڷ���

| ���� | ���ʲô���� | ȱʧ��� |
|------|--------------|----------|
| **`ingest`** | ����Ϣд������˽�д洢/���� | �ⲿ�������� transcript Ư�� |
| **`assemble`** | token Ԥ���ڷ������� messages + ��ѡ `systemPromptAddition` | ���Ự������Ĭ�ضϲ��ɿ� |
| **`compact`** | ���������û� `/compact` ʱ������ʷ | ֻ��ɾ�ļ�����дժҪ�����ɲ�� |
| **`afterTurn`** | �غϽ�����־û�״̬��������̨ compact | ������󣬼����� transcript ��һ�� |

��ѡ��`bootstrap`��`ingestBatch`��`prepareSubagentSpawn`��`onSubagentEnded`��

### 4.3 Legacy ���棺Ĭ���ҿ��⡸͸����

Ĭ�� **`legacy`** ������Ϊ���ٷ� + С��Ϻ���һ�£���

- **ingest / afterTurn**����Ϊ no-op��session manager ֱ�ӳ־û���Ϣ��  
- **assemble**������ pass-through��**sanitize �� validate �� limit** �ڼ��� attempt ������ɣ�  
- **compact**��ί������ summarization compaction��

**Ϊ�� legacy ���� assemble ���ٲ�һ�飿**  
������ attempt ����**˫�زü�**��˳��һ�£��ӿ�ռλ + ԭ·�����߼� = **����Ǩ�Ʒ���**��

### 4.4 ��������� `resolveContextEngine`

������ڣ�`plugins.slots.contextEngine`��exclusive slot��ͬʱ��һ��������Ч����

**�����붵��**��registry.ts + С��Ϻ ��8.1.1����

| ���� | ��Ϊ |
|------|------|
| ���� id δע�� / factory �״� / ��Լʧ�� | **���� legacy**����־�ɼ��� |
| legacy ����ʧ�� | **�״�**�����پ�Ĭ��������д�����ݣ� |
| �ɲ���ܾ� sessionKey/prompt ���� | `wrapResolvedContextEngine` ����������� |
| afterTurn/ingest �״� | �� `postTurnFinalizationSucceeded: false` + warn |
| bootstrap/maintenance ʧ�� | �� warn�������� Gateway ���� |
| �������������� compact | `delegateCompactionToRuntime` �� �������̸�ʽ |

**ownsCompaction**��`true` ʱ����ӵ�� compact��`false` ʱ�����Կ��� auto-compact���� `/compact` �Ե������ `compact()`��

**promptAuthority**��`preassembly_may_overflow` ʱȡ assembled �� pre-assembly ���Ƶ�**�ϱ���ֵ**���������Ա�����

### 4.5 �� Memory ����Ĺ�ϵ

> **Memory plugins��`plugins.slots.memory`���� Context Engine �Ƿ���ġ�**  
> Memory ����ṩ search/retrieval��Context Engine ����ģ�Ϳ���ʲô��  
> ���������� `buildMemorySystemPromptAddition(...)` �� active memory prompt תΪ `systemPromptAddition`��

### 4.6 �� Agent �� Context һ����

`subagent-registry.ts` ����ͬһ `resolveContextEngine`���������ӻỰ���ڲ��Բ�һ�¡�

---

## 5. L2��Skills ���� ��̬ע��ġ���λ���䡹

��С��Ϻ��⡷��8.2�C��8.4��**���ǶԻ����䣬���� Agent ����ʱע���˵����Ƭ�Ρ�**

### 5.1 ������ע��

- ��Դ��agent **workspace** + **`~/.openclaw/skills`**��  
- Լ����**per-agent allowlist**��  
- ʱ����Agent ����ʱ **skills ����** ���� system prompt��

### 5.2 �� L3 ���ڼ��������

| ά�� | Skills (L2) | ���ڼ��� (L3) |
|------|-------------|---------------|
| ���Ƶ�� | ���ļ��ű� | ��Ի�д�롢�������� |
| ע�뷽ʽ | �������� �� system | ���߼��� / bootstrap ����ע�� |
| �������� | ���̡����߹淶����ֹ�� | �û�ƫ�á���ʵ���ռ� |
| �𻵴��� | �����뱾��ע�� | �����ս�� + ��־ |

---

## 6. L3�����ڼ�������ϵ

��С��Ϻ��⡷��8.3 ���ⲻչ���洢��ʽ���������� OpenClaw �ٷ� **memory** ����ҳ���ɡ�

### 6.1 ������ѧ��Markdown ���� + �ɼ���

> OpenClaw remembers by writing plain Markdown in the agent workspace.  
> **The model only "remembers" what gets saved to disk.**

Ĭ�� workspace��`~/.openclaw/workspace`�������ã���

### 6.2 ��������ļ�

| �ļ� | ��ɫ | ���ز��� |
|------|------|----------|
| **`MEMORY.md`** | ���� curated �㣺durable facts��ƫ�á�standing decisions | **ÿ�� DM �Ự����**���ؽ� bootstrap |
| **`memory/YYYY-MM-DD.md`** | �����㣺�ռǡ��۲졢�ỰժҪ | **��**ÿ��ȫ��ע�룻�� `memory_search` / `memory_get` ���� |
| **`DREAMS.md`**����ѡ�� | Dreaming sweep ժҪ���������� | ��ѡ |

**����Ԥ��**��daily notes ���м�ֵ���� **distill �� MEMORY.md**�����Ƴ� stale ��Ŀ��

**Ԥ���ź�**���� `MEMORY.md` ���� bootstrap file budget�������ļ���������**ע��ģ�͵ĸ����ᱻ�ض�**��

### 6.3 ���乤�ߣ�Ĭ�� memory-core �ṩ��

- **`memory_search`**�����������embedding ���ú�֧�� hybrid������ + �ؼ��ʣ���  
- **`memory_get`**����ָ���ļ����з�Χ��

### 6.4 Action-sensitive memories���ж��߽���䣩

�漰���������ڡ��� session ���ӵ�ʱ��Ӧ��¼**��ʱ���ж�**��Memory ���������ģ������ approval/ɳ��/��ʱ����Ӳ���ơ�

### 6.5 Inferred commitments

���������� follow-up������ͨ�� **heartbeat** ��������ʽ������ **scheduled tasks**��

### 6.6 ������

| ��� | �ص� |
|------|------|
| **Builtin��Ĭ�ϣ�** | SQLite��keyword + vector + hybrid |
| **QMD** | ���� sidecar��rerank��query expansion |
| **Honcho** | AI-native �� session���û���ģ |
| **LanceDB**��memory-lancedb�� | auto-recall��auto-capture |

### 6.7 memory-wiki

����� active memory������ wiki �ṹ��claims��wiki ���ߡ�Obsidian vault��

### 6.8 Automatic memory flush

**compact** ǰĬ�Ͼ�Ĭ turn����д�� memory �ļ�����ժҪ����ʵ��

### 6.9 Dreaming

Opt-in��cron sweep�������ſأ�**�� deep promotion д MEMORY.md**��

### 6.10 CLI

```bash
openclaw memory status
openclaw memory search "query"
openclaw memory index --force
```

---

## 7. ������ Agent Loop��Compaction ��Эͬ

1. `agent` RPC �첽���� runId��  
2. `runEmbeddedPiAgent` ͬ sessionKey ���У�  
3. skills �������� system��  
4. `assemble` �� ģ�� �� ���ߣ��� `memory_search`����  
5. ��ʽ��� �� transcript��  
6. `afterTurn` / ingest��

Compaction��memory flush����ѡ���� compact ժҪ����ʷ �� �������� intact��

---

## 8. ������� Agent��·�ɡ�����

ÿ **Agent** ���� `agentDir`��`sessions`��**Binding** ӳ�� `agentId`��**sessionKey** �ٷֶԻ��ߣ�workspace �����������롣

---

## 9. �������ݴ����������ȫ��

| ģ�� | ���� | ������Ϊ |
|------|------|----------|
| Context Engine | �������ʧ�� | ���� legacy |
| Skills | �ļ��� | ������ע�� |
| Memory ��� | ����ʧ�� | �ս�� + ��־ |
| Memory | MEMORY.md �� budget | �ض�ע�븱�� |
| Agent | д����ʱ | busy ���� |
| Compaction | memory flush | Ĭ�Ͽ��� |

---

## 10. �롸��ͳ Agent ��Ŀ���ĵ�������

| ά�� | ��ͳ Agent | OpenClaw ������ϵ |
|------|------------|-------------------|
| ��ʷ�洢 | �ڴ��б� | sessionKey transcript ���� + д�� |
| ������ | �ض���� N �� | Context Engine �ɲ�� |
| ����֪ʶ | ��ѡ RAG һ�� | Markdown �ֲ� + ��� backend |
| ��̬֪ʶ | ���� system prompt | Skills ���� |
| ѹ�� | �� summary | compact + memory flush + dreaming |
| ���⻧ | �� | agentDir + bindings + sessionKey |

**����һ�仰**��OpenClaw �ѻỰ��ʷ�����ֿɼ������ġ���̬���ܡ����ڿɼ���֪ʶ�Ĳ�𿪣��� Gateway ��֤·������ assemble���ò����չ retrieval��

---

## 11. ������ Slot �ٲ�

```json5
{
  plugins: {
    slots: {
      contextEngine: "legacy",
      memory: "memory-core",
    },
  },
  agents: {
    defaults: {
      memorySearch: { provider: "openai" },
      compaction: { memoryFlush: { model: "ollama/qwen3:8b" } },
    },
  },
}
```

·����`~/.openclaw/openclaw.json`��`~/.openclaw/agents/<agentId>/`��workspace �����ļ���

---

## 12. ʵ�ֲο�����

| ·�� | ְ�� |
|------|------|
| `src/context-engine/types.ts` | ContextEngine �ӿ� |
| `src/context-engine/registry.ts` | resolveContextEngine |
| `src/context-engine/legacy.ts` | Ĭ��͸�� assemble |
| `src/agents/harness/context-engine-lifecycle.ts` | bootstrap/assemble/finalize |
| `src/routing/session-key.ts` | sessionKey ���� |
| `extensions/memory-core` | Ĭ�� memory ���� |
| `extensions/memory-wiki` | wiki ����� |
| `@openclaw/memory-lancedb` | LanceDB ���ڼ��� |

---

## 13. ʵ������

1. �����ȷ��Ĳ㣺transcript / assemble / skill / memory_search��  
2. ���Ự��ע compaction + memory flush��  
3. �� Context Engine �� `openclaw doctor`��  
4. �� Agent ȷ�� binding �� workspace ���롣

---

## 14. С��

OpenClaw ����ģ�鲢�ǵ�һ���񣬶��ǣ�

1. **L0 Transcript**��sessionKey ���̣����� + д����  
2. **L1 Context Engine**��·�ɺ� assemble��legacy Ĭ�ϣ��������չ��  
3. **L2 Skills**��������̬ע�룻  
4. **L3 Memory ���**��Markdown �ֲ� + �������� + ��ѡ wiki/dreaming��

��Դ�ͳ Agent����������**�ֲ㡢�ɲ�Ρ�����ơ��� doctor**��

---

## ��¼ A��Context Engine ʵ��ϸ�ڣ�С��Ϻ ��8.1 չ����

### A.1 resolveContextEngine

��ȡ slot �� factory ���� �� ��Լ��顣ʧ�ܻ��� legacy��legacy ʧ���״���`wrapResolvedContextEngine` ���ݾɲ��������

### A.2 harness �Ӻ�

- `bootstrapHarnessContextEngine`���״μ� session ��ʼ����  
- `assembleHarnessContextEngine`��stripRuntimeContextCustomMessages �� assemble��  
- `finalizeHarnessContextEngineTurn`��afterTurn �� ingestBatch��

### A.3 delegateCompactionToRuntime

������ `compact` ��ί�� `compactEmbeddedPiSessionDirect`��**���Կɲ�Σ����̼����ں���**��

### A.4 �� Agent

`lightContext` + `isolated` ������ `prepareSubagentSpawn`���ӻỰ������ bootstrap ��ʼ��

---

## ��¼ B����վ��·�ϵļ��䴥�㣨��7����5��

```
Provider �� ingest �� classify �� preflight �� resolveTurn
        �� resolveAgentRoute �� sessionKey �� ����д��
        �� assemble �� pi-agent �� durable deliver �� ��վ
```

Turn ©�������˹�����ǰ��classify ��·��ǰ���� reaction/typing��durable-delivery �� message ���߹���ȥ��ƽ�档

---

## ��¼ C��Memory �ļ����������ٷ���

- �û�����Remember that I prefer TypeScript���� д�� MEMORY.md �� daily notes��  
- MEMORY.md = curated���� raw transcript��  
- daily �� search ��������ÿ�� bootstrap ȫ��ע�룻  
- `/context list`��`openclaw doctor` �鿴�ض�״̬��

---

## ��¼ D��Memory Search �� Embedding

���� provider �� `memory_search` ֧�� hybrid��Ĭ�� OpenAI���ɸ� Gemini��Voyage��Mistral��Ollama��Bedrock �ȡ�

---

## ��¼ E���빤ҵ RAG Agent ����

| ά�� | OpenClaw | ��ҵ MemoryService |
|------|----------|-------------------|
| ���ڼ��� | Markdown + ��� | FAQ + Milvus + CRAG |
| ������ | Context Engine | memory_fetch + formatter |
| ��̬֪ʶ | Skills | prompts/*.txt |
| �ܴ� | ����ս�� | REJECT_TEMPLATE |

---

## ��¼ F���ٷ��ĵ�

- https://docs.openclaw.ai/concepts/memory  
- https://docs.openclaw.ai/concepts/context-engine  
- https://docs.openclaw.ai/concepts/agent-loop  
- https://docs.openclaw.ai/concepts/compaction  
- https://docs.openclaw.ai/plugins/plugin-inventory  

---

## ��¼ G�������

| ���� | ���� |
|------|------|
| sessionKey | �Ի��߱�ʶ |
| agentId | Agent workspace ��ʶ |
| assemble | ��װ����ģ������ |
| compact | ѹ����ʷ |
| memory flush | compact ǰд memory |
| dreaming | ��̨���� MEMORY.md |
| legacy | Ĭ�� Context Engine |
| skills ���� | ����ʱ��̬ skill ���� |

---

## ��¼ H��FAQ

**Q����û�е�һ MemoryService��**  
A��û�У������� L0�CL3 �ֲ� + memory ��� slot��

**Q��Context Engine �� memory �������**  
A��ǰ�߿ء����ֿ���ʲô�������߿ء����ڴ�ʲô����ô�ѡ���

**Q��Skills �������**  
A���㾲̬��λ֪ʶ������Ի���ʷ��

**Q��ѹ���ᶪ������**  
A��Ĭ�� memory flush �� compact ǰ�����̣���Ҫ��ʵӦд�� MEMORY.md��

**Q���� Agent �ᴮ������**  
A���� Agent ���� workspace��ע�� binding ���á�

---

## ��¼ I��С��Ϻ����еļ������ԭ��Ҫ��ժ¼

��С��Ϻ��⡷��8 ��ƪ�׻���**Context Engine �����������ʷ���������ָ�ģ�Ϳ���һ�Σ�Skills ��д����ʾ�ʵ�С����������ɲ���ṩ�����档**

��8.1 ǿ����**�Ự�Ѷ� sessionKey ֮��� assemble**��������Բ�Ӱ��·�ɡ�

��8.3 ��ȷ��**��չ������洢��ʽ**���� `docs/concepts/memory.md` Ϊ׼������ʧ�� **�����ս�� + ��־**��

��8.4 Skills��**�𻵻��� allowlist �� skill ������ע��**��

��5.4 ������**ͬ sessionKey ���� + �ļ�д��**���� transcript ��ΪȨ����ʷ��ǰ�ᡣ

��7.3 ·�ɣ�**identityLinks ��·�ɲ��һ peer**������ prompt �����˿ɿ���

��11.2 Prompt cache��**�������� transcript �ֽ�**����ѹ������ƽ�⡣

��13 С�����仰��**Gateway �ܵ��ȣ�����+·�ɾ�����˭��Agent+Context ������ģ�Ϳ�ʲô����ô�ء�**

---

## ��¼ J������ģ��˵���ʱ�򣨵��� DM ʾ����

```
T0  Telegram ����յ���Ϣ
T1  Turn: ingest �� classify �� resolveAgentRoute �� sessionKey
T2  �Ự���� acquire��д�� acquire
T3  transcript ׷�� user ��Ϣ��L0��
T4  contextEngine.assemble��L1����MEMORY.md ���� bootstrap��L3 ���֣�
T5  skills ������ system��L2��
T6  pi-agent ��ģ�ͣ����� memory_search��L3��
T7  ��ʽ assistant ���
T8  finalizeHarnessContextEngineTurn��afterTurn/ingest��L1��
T9  transcript �־û� assistant��L0����д�� release
T10 durable deliver �� Telegram
```

�����ִ��� compact��T4 ǰ���ܲ��� **memory flush turn**���� compact���� assemble  retry��

---

## ��¼ K������嵥�еļ��������չ

�� OpenClaw Plugin inventory��

| ��� | ���� |
|------|------|
| memory-core | Ĭ�ϣ�embedding + memory_search/get |
| memory-wiki | wiki vault + wiki ���� |
| memory-lancedb | LanceDB��auto-recall/capture |
| voyage / deepinfra / github-copilot �� | memoryEmbeddingProviders |
| tokenjuice | ѹ�� exec/bash ���߽�������ʡ context |

ж�ص�ǰ `plugins.slots.memory` ���ʱ��slot **�Զ�����Ϊ memory-core**��

---

*�ĵ��ꡣ���ڡ�С��Ϻ��⡷��8 �� OpenClaw �ٷ� memory/context-engine �ĵ����ɡ�*
