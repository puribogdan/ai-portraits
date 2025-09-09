'use client';

import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';

interface Result {
  style: string;
  path: string;
}

interface StatusData {
  status: string;
  progress?: string;
  results?: Result[];
}

export default function Status() {
  const params = useSearchParams();
  const job_id = params.get('job_id');
  const [status, setStatus] = useState<StatusData>({ status: '' });

  useEffect(() => {
    if (!job_id) return;

    const poll = setInterval(async () => {
      const res = await fetch(`http://localhost:8000/status/${job_id}`);
      const data = await res.json();
      setStatus(data);
      if (data.status === 'completed') clearInterval(poll);
    }, 5000);

    return () => clearInterval(poll);
  }, [job_id]);

  return (
    <div className="status p-8">
      <h1>Job Status</h1>
      {status.status === 'processing' && (
        <div className="progress">
          Generating portraits...
          <div
            className="progress-bar"
            style={{ width: status.progress || '0%' }}
          />
        </div>
      )}
      {status.results && (
        <div className="results grid gap-4 mt-4">
          {status.results.map((r) => (
            <div key={r.style}>
              <h3>{r.style}</h3>
              <img
                src={
                  r.path.startsWith('uploads/')
                    ? `http://localhost:8000/static/${r.path.split('/').pop()}`
                    : r.path
                }
                alt={r.style}
                className="w-48"
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
