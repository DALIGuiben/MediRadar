import Link from "next/link";
import type { Activity } from "@/types/doctor";
import { formatDate } from "./format";
export function ActivityFeed({ activities }: { activities: Activity[] }) {
  return (
    <section className="panel activity-panel">
      <div className="section-heading">
        <h2>Activité récente</h2>
        <span className="muted small">Démonstration</span>
      </div>
      <ol className="activity-list">
        {activities.map((activity) => (
          <li key={activity.id}>
            <span className="activity-dot" aria-hidden="true" />
            <div>
              <Link href={activity.href}>{activity.description}</Link>
              <time dateTime={activity.date}>{formatDate(activity.date)}</time>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
