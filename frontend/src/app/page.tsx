import Link from 'next/link';

export default function Home() {
  return (
    <div className="hero bg-gray-100 p-8 text-center">
      <h1 className="text-4xl">AI Professional Portraits</h1>
      <p>Upload 3 selfies, choose styles, get stunning headshots in minutes!</p>
      <div className="examples grid md:grid-cols-2 gap-4 mt-8">
        <div className="before">
          <h2>Before</h2>
          <img src="/placeholder-selfie.jpg" alt="Selfie" className="w-full" />
        </div>
        <div className="after">
          <h2>After</h2>
          <img
            src="/placeholder-portrait.jpg"
            alt="Portrait"
            className="w-full"
          />
        </div>
      </div>
      <Link
        href="/upload"
        className="btn bg-blue-500 text-white px-4 py-2 mt-4"
      >
        Get Started
      </Link>
    </div>
  );
}
