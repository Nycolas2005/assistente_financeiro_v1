import { PageHeader } from "../components/PageHeader";
import { StateMessage } from "../components/StateMessage";

type EmptyPageProps = { title: string; description: string; message: string };

export function EmptyPage({ title, description, message }: EmptyPageProps) {
  return (
    <>
      <PageHeader title={title} description={description} />
      <StateMessage kind="empty" message={message} />
    </>
  );
}
