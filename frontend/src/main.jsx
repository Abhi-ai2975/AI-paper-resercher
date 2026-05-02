import React, { useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowUpRight,
  BookOpen,
  Brain,
  CalendarDays,
  CheckCircle2,
  ChevronDown,
  Clock3,
  ExternalLink,
  FileText,
  Filter,
  Loader2,
  RefreshCcw,
  Search,
  Sparkles,
  Target,
  Zap
} from 'lucide-react';
import './styles.css';

const categories = [
  { label: 'All', value: '' },
  { label: 'AI', value: 'cs.AI' },
  { label: 'Machine Learning', value: 'cs.LG' },
  { label: 'Computer Vision', value: 'cs.CV' },
  { label: 'NLP', value: 'cs.CL' },
  { label: 'Information Retrieval', value: 'cs.IR' },
  { label: 'Robotics', value: 'cs.RO' },
  { label: 'Statistics ML', value: 'stat.ML' }
];

const quickTopics = [
  'retrieval augmented generation',
  'large language models',
  'AI agents',
  'diffusion models',
  'robot learning'
];

function App() {
  const [query, setQuery] = useState('retrieval augmented generation');
  const [category, setCategory] = useState('cs.AI');
  const [days, setDays] = useState(14);
  const [maxResults, setMaxResults] = useState(8);
  const [includeSeen, setIncludeSeen] = useState(false);
  const [papers, setPapers] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [lastSearch, setLastSearch] = useState(null);

  const selectedPaper = useMemo(
    () => papers.find((paper) => paper.id === selectedId) ?? papers[0],
    [papers, selectedId]
  );

  async function runSearch(event) {
    event?.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      setError('Enter a research topic first.');
      return;
    }

    setLoading(true);
    setError('');
    setLastSearch({ query: trimmed, category, days, maxResults });

    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: trimmed,
          category,
          days,
          maxResults,
          includeSeen,
          markSeen: true
        })
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Search failed.');
      }
      setPapers(data.papers || []);
      setSelectedId(data.papers?.[0]?.id ?? null);
    } catch (searchError) {
      setError(searchError.message);
      setPapers([]);
      setSelectedId(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow">
            <Sparkles size={16} />
            Live research triage
          </div>
          <h1>AI Paper Researcher</h1>
          <p>
            Track fresh papers, compress abstracts into useful signals, and spot what changed without living in arXiv tabs.
          </p>
        </div>

        <form className="search-console" onSubmit={runSearch}>
          <div className="query-row">
            <Search size={22} />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search a topic, method, benchmark, or field"
            />
            <button className="primary-button" type="submit" disabled={loading}>
              {loading ? <Loader2 className="spin" size={19} /> : <Zap size={19} />}
              Research
            </button>
          </div>

          <div className="quick-topics">
            {quickTopics.map((topic) => (
              <button type="button" key={topic} onClick={() => setQuery(topic)}>
                {topic}
              </button>
            ))}
          </div>

          <div className="control-grid">
            <label>
              <span><Filter size={15} /> Category</span>
              <select value={category} onChange={(event) => setCategory(event.target.value)}>
                {categories.map((item) => (
                  <option key={item.label} value={item.value}>{item.label}</option>
                ))}
              </select>
            </label>

            <label>
              <span><CalendarDays size={15} /> Days</span>
              <input
                type="range"
                min="1"
                max="60"
                value={days}
                onChange={(event) => setDays(Number(event.target.value))}
              />
              <strong>{days}</strong>
            </label>

            <label>
              <span><BookOpen size={15} /> Papers</span>
              <input
                type="number"
                min="1"
                max="50"
                value={maxResults}
                onChange={(event) => setMaxResults(Number(event.target.value))}
              />
            </label>

            <label className="toggle-row">
              <input
                type="checkbox"
                checked={includeSeen}
                onChange={(event) => setIncludeSeen(event.target.checked)}
              />
              <span>Include seen papers</span>
            </label>
          </div>
        </form>
      </section>

      {error && (
        <div className="error-panel">
          <RefreshCcw size={18} />
          {error}
        </div>
      )}

      <section className="workspace">
        <aside className="paper-list" aria-label="Paper results">
          <div className="section-title">
            <div>
              <span>Results</span>
              <strong>{papers.length} papers</strong>
            </div>
            {lastSearch && <small>{lastSearch.days} days · {lastSearch.category || 'all categories'}</small>}
          </div>

          {loading && <LoadingList />}

          {!loading && papers.length === 0 && (
            <div className="empty-state">
              <Brain size={34} />
              <h2>No papers loaded</h2>
              <p>Run a search to build a research briefing from newly updated papers.</p>
            </div>
          )}

          {!loading && papers.map((paper, index) => (
            <button
              className={`paper-card ${selectedPaper?.id === paper.id ? 'active' : ''}`}
              key={paper.id}
              onClick={() => setSelectedId(paper.id)}
              style={{ '--delay': `${index * 70}ms` }}
            >
              <span className="paper-card-top">
                <small>{paper.source}</small>
                <small><Clock3 size={13} /> {formatDate(paper.updated)}</small>
              </span>
              <strong>{paper.title}</strong>
              <span className="category-strip">
                {paper.categories.slice(0, 3).map((item) => <em key={item}>{item}</em>)}
              </span>
            </button>
          ))}
        </aside>

        <section className="paper-detail">
          {selectedPaper ? <PaperDetail paper={selectedPaper} /> : <InsightBoard />}
        </section>
      </section>
    </main>
  );
}

function PaperDetail({ paper }) {
  return (
    <article className="detail-card">
      <div className="detail-header">
        <div>
          <span className="source-pill"><CheckCircle2 size={15} /> {paper.source}</span>
          <h2>{paper.title}</h2>
        </div>
        <div className="link-actions">
          <a href={paper.url} target="_blank" rel="noreferrer">
            <ExternalLink size={17} /> arXiv
          </a>
          {paper.pdfUrl && (
            <a href={paper.pdfUrl} target="_blank" rel="noreferrer">
              <FileText size={17} /> PDF
            </a>
          )}
        </div>
      </div>

      <div className="meta-row">
        <span><CalendarDays size={15} /> Updated {formatDate(paper.updated)}</span>
        <span>{paper.authors.slice(0, 5).join(', ')}{paper.authors.length > 5 ? ', et al.' : ''}</span>
      </div>

      <div className="insight-grid">
        <Insight icon={<Brain size={20} />} title="Summary" body={paper.shortSummary} />
        <Insight icon={<Sparkles size={20} />} title="New thing" body={paper.newThing} accent />
        <Insight icon={<Target size={20} />} title="Problem solved" body={paper.problemSolved} />
        <Insight icon={<ArrowUpRight size={20} />} title="Why it matters" body={paper.whyItMatters} />
      </div>

      <details className="abstract-block">
        <summary>Read abstract <ChevronDown size={16} /></summary>
        <p>{paper.abstract}</p>
      </details>
    </article>
  );
}

function Insight({ icon, title, body, accent = false }) {
  return (
    <section className={`insight ${accent ? 'accent' : ''}`}>
      <div>{icon}<h3>{title}</h3></div>
      <p>{body}</p>
    </section>
  );
}

function InsightBoard() {
  return (
    <div className="insight-board">
      <div className="orbit">
        <span />
        <span />
        <span />
      </div>
      <h2>Search turns papers into a briefing.</h2>
      <p>The app will fetch recent trusted-source papers and organize each one by contribution, problem, and practical meaning.</p>
    </div>
  );
}

function LoadingList() {
  return (
    <div className="loading-list">
      {[0, 1, 2, 3].map((item) => (
        <div className="skeleton-card" key={item} style={{ '--delay': `${item * 90}ms` }}>
          <span />
          <strong />
          <em />
        </div>
      ))}
    </div>
  );
}

function formatDate(value) {
  return new Intl.DateTimeFormat('en', { month: 'short', day: 'numeric', year: 'numeric' }).format(new Date(value));
}

createRoot(document.getElementById('root')).render(<App />);

