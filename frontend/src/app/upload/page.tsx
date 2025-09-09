'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function Upload() {
  const router = useRouter();
  const [files, setFiles] = useState<File[]>([]);
  const [selectedStyles, setSelectedStyles] = useState<string[]>([]);
  const [email, setEmail] = useState('');

  const toggleStyle = (s: string) => {
    setSelectedStyles((prev) =>
      prev.includes(s) ? prev.filter((p) => p !== s) : [...prev, s].slice(0, 4)
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (
      files.length !== 3 ||
      !email ||
      selectedStyles.length < 2 ||
      selectedStyles.length > 4
    ) {
      alert('Please select exactly 3 files, a valid email, and 2-4 styles.');
      return;
    }
    const formData = new FormData();
    formData.append('front_image', files[0]);
    formData.append('side_image', files[1]);
    formData.append('back_image', files[2]);
    selectedStyles.forEach((s) => formData.append('styles', s));
    formData.append('email', email);
    const res = await fetch('http://localhost:8000/upload', {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();
    if (data.job_id) {
      await fetch(`http://localhost:8000/generate`, {
        method: 'POST',
        body: JSON.stringify({ job_id: data.job_id }),
        headers: { 'Content-Type': 'application/json' },
      });
      router.push(`/status?job_id=${data.job_id}`);
    }
  };

  return (
    <div className="upload p-8">
      <h1 className="text-2xl">Upload Your Batch Images</h1>
      <form onSubmit={handleSubmit}>
        <div className="guide mt-4">
          <h2>Instructions</h2>
          <p>Please select exactly three images in the following order:</p>
          <p>1. Front view, neutral expression.</p>
          <p>2. Side angle (profile).</p>
          <p>3. Back view.</p>
          <p>Ensure clear lighting, no hats or glasses.</p>
        </div>
        <div className="files mt-4">
          <label htmlFor="batch">
            Select three images (front, side, back in order):
          </label>
          <input
            type="file"
            id="batch"
            multiple
            onChange={(e) => setFiles(Array.from(e.target.files || []))}
            accept="image/*"
          />
        </div>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Your email"
          required
        />
        <div className="styles mt-4">
          <h2>Select 2-4 Styles</h2>
          {[
            'business',
            'modern founder',
            'futuristic CEO',
            'lifestyle rooftop',
          ].map((s) => (
            <label key={s}>
              <input
                type="checkbox"
                value={s}
                checked={selectedStyles.includes(s)}
                onChange={(e) => toggleStyle(s)}
              />
              {s}
            </label>
          ))}
        </div>
        <button type="submit" className="btn">
          Submit
        </button>
      </form>
    </div>
  );
}
