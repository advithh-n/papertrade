export default function DashboardLayout({
  children,
  portfolio,
  challenges,
  watchlist,
}: {
  children: React.ReactNode;
  portfolio: React.ReactNode;
  challenges: React.ReactNode;
  watchlist: React.ReactNode;
}) {
  return (
    <div className="space-y-6">
      {children}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">{portfolio}</div>
        <div className="space-y-6">
          {challenges}
          {watchlist}
        </div>
      </div>
    </div>
  );
}
